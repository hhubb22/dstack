import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import picos_templates as tool


class TemplateLookupTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.addCleanup(self.tmp.cleanup)

    def run_tool(self, *args):
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            rc = tool.main(['--root', str(self.root), *args])
        return rc, json.loads(output.getvalue())

    def test_split_structure_constraints_and_ancestor_instances(self):
        (self.root / 'a.tp').write_text('''protocols { demo { ca @:txt {
            window:u32 = 0;
        } } }
        protocols { demo { %modinfo: depends interfaces;
            ca @ { %mandatory: $(@.window);
                window { %allow-range: $(@) "0" "1000"; }
            }
        } }''')
        rc, data = self.run_tool('--file', 'a.tp', '--query', 'window')
        self.assertEqual(rc, 0)
        records = {r['path']: r for r in data['records']}
        leaf = records['protocols demo ca window']
        self.assertEqual(len(leaf['declarations']), 2)
        self.assertIn('"1000"', leaf['properties'][0]['text'])
        ancestor = records['protocols demo ca']
        self.assertTrue(ancestor['context_only'])
        self.assertIn('@:txt', ancestor['declarations'][0]['text'])
        self.assertIn('%mandatory', ancestor['properties'][0]['text'])

    def test_symlink_to_common_templates(self):
        common = self.root / 'common'
        common.mkdir()
        (common / 'a.tp').write_text('demo { window:u32; }')
        (self.root / 'a.tp').symlink_to(common / 'a.tp')
        rc, data = self.run_tool('--find', 'window')
        self.assertEqual(rc, 0)
        self.assertEqual(data['files'][0]['resolved'], str((common / 'a.tp').resolve()))
        rc, data = self.run_tool('--file', 'a.tp', '--query', 'window')
        self.assertEqual(rc, 0)

    def test_quotes_comments_and_source_lines(self):
        source = '''// opening comment
demo {
  %help: "literal { ; } // not a comment";
  /* { fake:u32; } */
  value:txt = "escaped \\\" brace }";
}'''
        data = tool.parse(source, 'a.tp', 'configuration')
        self.assertEqual(data['demo']['properties'][0]['source'], 'a.tp:3')
        self.assertEqual(data['demo value']['declarations'][0]['source'], 'a.tp:5')

    def test_cross_file_definitions_are_merged(self):
        (self.root / 'a.tp').write_text('demo { value:u32; }')
        (self.root / 'b.tp').write_text('demo { value { %allow-range: $(@) "1" "5"; } }')
        rc, data = self.run_tool('--file', 'a.tp', '--file', 'b.tp', '--query', 'value')
        self.assertEqual(rc, 0)
        leaf = next(r for r in data['records'] if r['path'] == 'demo value')
        self.assertEqual(len(leaf['declarations']), 2)
        self.assertEqual(leaf['properties'][0]['source'], 'b.tp:1')

    def test_operation_pattern_and_module_preserved(self):
        source = '''show interface $(interface.gigabit-ethernet.*) {
            %command: "tools/read -i $3" %help: HELP;
            %module: interfaces;
            %tag: HELP "Show interface";
        }'''
        data = tool.parse(source, 'a.cmds', 'operation')
        record = data['show interface $(interface.gigabit-ethernet.*)']
        self.assertIn('%module: interfaces', [p['text'] for p in record['properties']])
        self.assertNotIn('tools/read', json.dumps(data))

    def test_start_commit_binding_is_not_exposed(self):
        source = '''interface {
            %modinfo: depends core;
            %modinfo: start_commit xrl "internal/start_transaction";
        }'''
        data = tool.parse(source, 'a.tp', 'configuration')
        self.assertNotIn('internal/start_transaction', json.dumps(data))
        self.assertEqual(data['interface']['properties'][0]['text'], '%modinfo: depends core')

    def test_group_is_distinct_from_command(self):
        (self.root / 'a.cmds').write_text('''show interface {
            %command: "" %help: "Group";
        }
        show interface <ifname> {
            %command: "tools/read -i $3" %help: "Read one";
        }''')
        rc, data = self.run_tool('--file', 'a.cmds', '--query', 'show interface')
        self.assertEqual(rc, 0)
        records = {r['path']: r for r in data['records']}
        self.assertFalse(records['show interface']['has_backend_command'])
        self.assertTrue(records['show interface <ifname>']['has_backend_command'])

    def test_conflicting_command_bindings_are_not_guessed(self):
        (self.root / 'a.cmds').write_text('show demo { %command: ""; }')
        (self.root / 'b.cmds').write_text('show demo { %command: "tools/read"; }')
        rc, data = self.run_tool('--file', 'a.cmds', '--file', 'b.cmds', '--query', 'show demo')
        self.assertEqual(rc, 0)
        self.assertIsNone(data['records'][0]['has_backend_command'])
        self.assertTrue(data['records'][0]['binding_conflict'])

    def test_unknown_or_malformed_syntax_fails_closed(self):
        cases = ['demo { value:u32;', 'demo { value:u32 }', 'demo { value:u32; } }',
                 '#include "other.tp"\ndemo {}', 'demo { strange statement; }',
                 'demo { %help: "unclosed; }']
        for source in cases:
            with self.subTest(source=source):
                with self.assertRaises(tool.TemplateError):
                    tool.parse(source, 'a.tp', 'configuration')

    def test_unknown_constraints_are_preserved(self):
        data = tool.parse('demo { %future-constraint: "test"; }', 'a.tp', 'configuration')
        self.assertIn('%future-constraint', data['demo']['properties'][0]['text'])

    def test_bounded_output_is_not_partial_constraints(self):
        source = 'demo {' + ''.join(f'value{i}:txt;\n' for i in range(100)) + '}'
        (self.root / 'a.tp').write_text(source)
        rc, data = self.run_tool('--file', 'a.tp', '--query', 'demo', '--max-chars', '1000')
        self.assertEqual(rc, 3)
        self.assertEqual(data['status'], 'refine_query')
        self.assertNotIn('records', data)

    def test_missing_template_and_missing_path_are_distinct(self):
        rc, data = self.run_tool('--file', 'absent.tp', '--query', 'window')
        self.assertEqual((rc, data['status']), (2, 'error'))
        (self.root / 'a.tp').write_text('demo { value:u32; }')
        rc, data = self.run_tool('--file', 'a.tp', '--query', 'absent')
        self.assertEqual((rc, data['status']), (3, 'no_match'))

    def test_no_path_traversal(self):
        rc, data = self.run_tool('--file', '../secret.tp', '--query', 'window')
        self.assertEqual((rc, data['status']), (2, 'error'))

    def test_root_discovery_ignores_unrelated_process_quotes(self):
        results = [SimpleNamespace(stdout='Templates directory := /pica/default', stderr=''),
                   SimpleNamespace(stdout="python3 -c 'unmatched\n/pica/bin/pica_sh -t /pica/custom")]
        with patch.object(tool.subprocess, 'run', side_effect=results):
            self.assertEqual(tool.discover_root(), Path('/pica/custom'))


if __name__ == '__main__':
    unittest.main()
