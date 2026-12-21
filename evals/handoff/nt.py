from math import isclose, nextafter, inf
from string import ascii_uppercase


def test2(m):
    assert m.history([]) == []
    events = [('B', 7), ('A', 7), ('B', 3), ('B', 7), ('A', 7)]
    assert m.history(events) == [('B', 7), ('A', 7), ('B', 3)]
    assert m.cancel(False, None, 8) is True
    assert m.cancel(True, None, 8) is True
    assert m.cancel(True, 9, 8) is True
    assert m.cancel(True, 9, 10) is False
    # 扫描与撤销同刻待定。


def test4(m):
    for h in (0, 24, nextafter(48., 0.)):
        assert m.play(h, True, False, False, True) is True, h
    for h in (48, nextafter(48., inf), 49):
        assert m.play(h, True, False, False, True) is False, h
    assert m.play(48, True, False, True, True) is True
    for synced in (True, False):
        for renewed in (True, False):
            for h in (1, 48):
                assert m.play(h, True, True, renewed, synced) is False, (h, renewed, synced)
    # 未同步且本地未知的撤权不设预期。


def test5(m):
    for raw, alarms, readings in [
        ([], [], []),
        ([-9999], [], []),
        ([301,302,303,-9999,301,302], [1,5], [30.1,30.2,30.3,30.1,30.2]),
        ([301,-9999,301], [], [30.1,30.1]),
        ([301,300,301,301,300,302,302], [3,6], [30.1,30,30.1,30.1,30,30.2,30.2]),
        ([302,299,302,302,302,302], [3], [30.2,29.9,30.2,30.2,30.2,30.2]),
        ([-10000,-9998,-1,0,1], [], [-1000,-999.8,-0.1,0,0.1]),
    ]:
        actual, values = m.measure(raw)
        assert actual == alarms, (raw, actual)
        assert len(values) == len(readings), (raw, values)
        assert all(isclose(a,b,rel_tol=0,abs_tol=1e-10) for a,b in zip(values,readings)), (raw, values)


def test6(m):
    for letter in ascii_uppercase:
        assert m.valid(letter) is True, letter
    for n in range(1,9):
        assert m.valid('A'*n) is True, n
        assert m.valid('ZYXWVUTS'[:n]) is True, n
    for s in ('', 'A'*9, 'ABCDEFGH1', 'a', 'AbC', '0', 'A1', 'Ａ', 'Ä', 'Α',
              ' A', 'A ', 'A B', 'A\n', 'A\nB', 'A\r', 'A\tB', 'A\0', '@', '[', '_', '-'):
        assert m.valid(s) is False, repr(s)
