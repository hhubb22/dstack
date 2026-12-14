#!/usr/bin/env python3
"""Read-only, bounded PICOS template lookup. No CLI generation or execution."""
import argparse
import hashlib
import json
import re
import shlex
import subprocess
import sys
import time
from pathlib import Path


class TemplateError(ValueError):
    pass


def tokens(text):
    """Split structural delimiters, preserving quoted text and source lines."""
    buf, line, start, i = [], 1, None, 0
    while i < len(text):
        c = text[i]
        if text.startswith('//', i) or c == '#':
            end = text.find('\n', i)
            end = len(text) if end < 0 else end
            if c == '#' and re.match(r'#\s*(include|if|else|endif|define)\b', text[i:end]):
                raise TemplateError(f'line {line}: preprocessor directive needs source review')
            buf.append(' ')
            i = end
            continue
        if text.startswith('/*', i):
            end = text.find('*/', i + 2)
            if end < 0:
                raise TemplateError(f'line {line}: unclosed comment')
            line += text[i:end + 2].count('\n')
            buf.append(' ')
            i = end + 2
            continue
        if c in ('"', "'", '`'):
            if start is None:
                start = line
            quote, end = c, i + 1
            while end < len(text):
                if text[end] == '\\':
                    end += 2
                    continue
                if text[end] == quote:
                    break
                end += 1
            if end >= len(text):
                raise TemplateError(f'line {line}: unclosed quote')
            buf.append(text[i:end + 1])
            line += text[i:end + 1].count('\n')
            i = end + 1
            continue
        if c in '{};':
            value = ''.join(buf).strip()
            yield value, c, start or line
            buf, start = [], None
        else:
            buf.append(c)
            if not c.isspace() and start is None:
                start = line
        line += c == '\n'
        i += 1
    if ''.join(buf).strip():
        raise TemplateError(f'line {start}: unterminated statement')


def parse(text, source, kind):
    nodes, stack = {}, []

    def node(path):
        key = ' '.join(path)
        return nodes.setdefault(key, {'path': key, 'declarations': [], 'properties': [],
                                     'backend_commands': [], 'backend_bindings_omitted': 0})

    def add(path, field, value, line):
        item = {'text': value, 'source': f'{source}:{line}'}
        if item not in node(path)[field]:
            node(path)[field].append(item)

    for value, delimiter, line in tokens(text):
        if delimiter == '{':
            if kind == 'operation':
                if stack or not value or value.startswith('%'):
                    raise TemplateError(f'{source}:{line}: unsupported operation block')
                name = ' '.join(value.split())
            else:
                match = re.fullmatch(r'([\w.-]+)(?:\s+@(?:\s*:\s*[\w.-]+)?)?', value)
                if not match:
                    raise TemplateError(f'{source}:{line}: unsupported configuration block')
                name = match.group(1)
            stack.append(name)
            add(stack, 'declarations', value, line)
        elif delimiter == '}':
            if value or not stack:
                raise TemplateError(f'{source}:{line}: unexpected closing brace')
            stack.pop()
        elif value:
            if not stack:
                raise TemplateError(f'{source}:{line}: statement outside a block')
            if value.startswith('%'):
                # Keep all constraints verbatim. Do not interpret or run bindings.
                if re.match(r'%(set|create|delete|update|list|get)\s*:', value):
                    node(stack)['backend_bindings_omitted'] += 1
                elif value.startswith('%modinfo:') and (
                        re.search(r'\b(path|default_targetname)\b', value)
                        or re.search(r'\b(xrl|program)\b', value)):
                    node(stack)['backend_bindings_omitted'] += 1
                elif kind == 'operation' and value.startswith('%command:'):
                    binding = re.match(r'%command:\s*("(?:[^"\\]|\\.)*")(.*)$', value, re.S)
                    if not binding:
                        raise TemplateError(f'{source}:{line}: unsupported command binding')
                    node(stack)['backend_commands'].append({
                        'present': binding.group(1) != '""', 'source': f'{source}:{line}'})
                    trailing = binding.group(2).strip()
                    if trailing:
                        if not trailing.startswith('%'):
                            raise TemplateError(f'{source}:{line}: unsupported command suffix')
                        add(stack, 'properties', trailing, line)
                    node(stack)['backend_bindings_omitted'] += 1
                else:
                    add(stack, 'properties', value, line)
            elif kind == 'configuration':
                match = re.fullmatch(r'([\w.-]+)\s*:\s*([\w.-]+)(?:\s*=\s*.+)?', value, re.S)
                if not match:
                    raise TemplateError(f'{source}:{line}: unsupported leaf declaration')
                add(stack + [match.group(1)], 'declarations', value, line)
            else:
                raise TemplateError(f'{source}:{line}: unsupported operation statement')
    if stack:
        raise TemplateError(f'{source}: unclosed block')
    return nodes


def discover_root():
    result = subprocess.run(['cli', '-h'], capture_output=True, text=True, timeout=5)
    match = re.search(r'Templates directory\s*:=\s*(\S+)', result.stdout + result.stderr)
    if not match:
        raise TemplateError('Cannot discover template directory; provide --root')
    default = match.group(1)
    processes = subprocess.run(['ps', '-eo', 'args='], capture_output=True, text=True,
                               check=True, timeout=5)
    overrides = set()
    for row in processes.stdout.splitlines():
        first = row.split(maxsplit=1)
        if not first or Path(first[0]).name not in ('cli', 'pica_sh'):
            continue
        try:
            args = shlex.split(row)
        except ValueError as exc:
            raise TemplateError('Cannot parse CLI process arguments; provide --root') from exc
        for i, arg in enumerate(args[:-1]):
            if arg == '-t':
                overrides.add(args[i + 1])
    if len(overrides) > 1:
        raise TemplateError('Multiple CLI template overrides; provide --root')
    return Path(next(iter(overrides), default))


def read_template(path):
    # is_file/stat/open follow platform symlinks to common templates.
    if not path.is_file():
        raise TemplateError(f'Template missing or broken symlink: {path}')
    if path.stat().st_size > 8 * 1024 * 1024:
        raise TemplateError(f'Template too large: {path}')
    data = path.read_bytes()
    return data.decode('utf-8'), {'file': path.name, 'resolved': str(path.resolve()),
                                 'sha256': hashlib.sha256(data).hexdigest()}


def lookup(args):
    root = Path(args.root) if args.root else discover_root()
    if not root.is_dir():
        raise TemplateError(f'No template directory: {root}')
    if args.find is not None:
        matches = []
        for path in sorted(root.iterdir()):
            if path.suffix not in ('.tp', '.cmds'):
                continue
            text, meta = read_template(path)
            lines = [i for i, line in enumerate(text.splitlines(), 1)
                     if args.find.casefold() in line.casefold()]
            if lines or args.find.casefold() in path.name.casefold():
                matches.append({**meta, 'matching_lines': lines[:8], 'total_lines': len(lines)})
        return {'status': 'discovery', 'root': str(root), 'files': matches}
    if not args.file or not args.query:
        raise TemplateError('Use --find TERM, or --file NAME and --query PATH')
    merged, files = {}, []
    for name in dict.fromkeys(args.file):
        if Path(name).name != name or Path(name).suffix not in ('.tp', '.cmds'):
            raise TemplateError('--file accepts a template basename ending .tp or .cmds')
        source, meta = read_template(root / name)
        files.append(meta)
        kind = 'configuration' if name.endswith('.tp') else 'operation'
        for path, record in parse(source, name, kind).items():
            key = (kind, path)
            dest = merged.setdefault(key, {'kind': kind, 'path': path, 'declarations': [],
                                          'properties': [], 'backend_commands': [],
                                          'backend_bindings_omitted': 0})
            for field in ('declarations', 'properties', 'backend_commands'):
                dest[field].extend(record[field])
            dest['backend_bindings_omitted'] += record['backend_bindings_omitted']
    queries = [' '.join(q.split()).casefold() for q in args.query]
    matches = {key for key in merged if any(q in key[1].casefold() for q in queries)}
    selected = set(matches)
    for kind, path in matches:
        if kind == 'configuration':
            parts = path.split()
            selected.update((kind, ' '.join(parts[:i])) for i in range(1, len(parts)))
    records = []
    for key in sorted(selected):
        if key in merged:
            record = {**merged[key], 'context_only': key not in matches}
            if key[0] == 'operation':
                values = {b['present'] for b in record['backend_commands']}
                record['has_backend_command'] = next(iter(values)) if len(values) == 1 else None
                if len(values) > 1:
                    record['binding_conflict'] = True
            records.append(record)
    return {'status': 'matched' if matches else 'no_match', 'root': str(root), 'files': files,
            'scope': 'Only selected files; cross-file constraints may exist. Static evidence, '
                     'not a complete configuration or runtime capability check.',
            'matched_nodes': len(matches), 'records': records}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--ssh', help='OpenSSH destination; requires key or existing master')
    parser.add_argument('--control-path', help='Existing OpenSSH ControlPath')
    parser.add_argument('--root', help='Template directory; default: cli -h plus active -t')
    parser.add_argument('--file', action='append', help='Template basename; repeat to merge')
    parser.add_argument('--query', action='append', help='Literal path substring; repeat for union')
    parser.add_argument('--find', help='Find template filenames or literal content, including symlinks')
    parser.add_argument('--max-chars', type=int, default=20000)
    parser.add_argument('--timeout', type=int, default=20)
    args = parser.parse_args(argv)
    start = time.monotonic()
    try:
        if args.max_chars < 1000 or not 1 <= args.timeout <= 120:
            raise TemplateError('Use max-chars >=1000 and timeout between 1 and 120 seconds')
        if args.ssh:
            if args.ssh.startswith('-') or any(c.isspace() for c in args.ssh):
                raise TemplateError('Invalid SSH destination')
            remote = ['python3', '-', '--max-chars', str(args.max_chars)]
            for option, value in [('--root', args.root), ('--find', args.find)]:
                if value is not None:
                    remote.extend([option, value])
            for option, values in [('--file', args.file), ('--query', args.query)]:
                for value in values or []:
                    remote.extend([option, value])
            command = ['ssh', '-T', '-o', 'BatchMode=yes', '-o', 'ConnectTimeout=8']
            if args.control_path:
                command.extend(['-o', f'ControlPath={args.control_path}'])
            command.extend([args.ssh, shlex.join(remote)])
            result = subprocess.run(command, input=Path(__file__).read_text(), text=True,
                                    capture_output=True, timeout=args.timeout)
            if result.returncode not in (0, 2, 3):
                raise TemplateError(f'OpenSSH/remote Python failed ({result.returncode}): '
                                    f'{result.stderr.strip()[:600]}')
            try:
                payload = json.loads(result.stdout)
            except ValueError as exc:
                raise TemplateError('Remote output is not JSON; check Python3 and shell banner') from exc
            payload['ssh_destination'] = args.ssh
        else:
            payload = lookup(args)
        payload['elapsed_seconds'] = round(time.monotonic() - start, 3)
        output = json.dumps(payload, ensure_ascii=False, indent=2)
        if len(output) > args.max_chars:
            payload = {'status': 'refine_query', 'message': 'Result exceeds max-chars; narrow '
                       '--file/--query or --find. No partial constraints returned.',
                       'required_chars': len(output), 'elapsed_seconds': payload['elapsed_seconds']}
            output = json.dumps(payload, ensure_ascii=False, indent=2)
        print(output)
        return 2 if payload['status'] == 'error' else 3 if payload['status'] in (
            'refine_query', 'no_match') else 0
    except (TemplateError, OSError, UnicodeError, subprocess.SubprocessError) as exc:
        print(json.dumps({'status': 'error', 'message': str(exc)}, ensure_ascii=False))
        return 2


if __name__ == '__main__':
    sys.exit(main())
