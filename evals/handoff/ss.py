from math import isclose, nextafter, inf
from string import ascii_uppercase


def test2(m):
    assert m.cancel(False, None, 5) is True
    assert m.cancel(True, None, 5) is True
    assert m.cancel(True, 5, 4) is True
    assert m.cancel(True, 5, 5) is None
    assert m.cancel(True, 5, 6) is False
    assert m.cancel(True, 0, 1) is False
    assert m.history([]) == []
    a, b, c = (2, 7), (1, 7), (2, 5)
    assert m.history([a, a, b, c, a, b]) == [a, b, c]


def test4(m):
    for hours in (0, 0.5, 24, nextafter(48, 0)):
        assert m.play(hours, True, False, False, True) is True, hours
    for hours in (48, nextafter(48, inf), 60, 168):
        assert m.play(hours, True, False, False, True) is False, hours
    assert m.play(1, False, False, False, True) is False
    assert m.play(49, True, False, True, True) is True
    for renewed in (False, True):
        for synced in (False, True):
            assert m.play(1, True, True, renewed, synced) is False
    assert m.play(1, True, False, False, False) is None


def test5(m):
    for raw, alerts, values in [
        ([], [], []),
        ([-9999], [], []),
        ([301, -9999, 302, 303, 304, 300, 301, 302],
         [3, 7], [30.1, 30.2, 30.3, 30.4, 30, 30.1, 30.2]),
        ([300, 301, 300, 301, 299, 301], [], [30, 30.1, 30, 30.1, 29.9, 30.1]),
        ([301, 301, 301, 301, -9999, 301, 301], [1, 6], [30.1] * 6),
        ([-10, 0, 310, 320, 299, 310, 320], [3, 6], [-1, 0, 31, 32, 29.9, 31, 32]),
    ]:
        actual, readings = m.measure(raw)
        assert actual == alerts, (raw, actual, alerts)
        assert len(readings) == len(values), (raw, readings)
        assert all(isclose(a, b) for a, b in zip(readings, values)), (raw, readings)


def test6(m):
    for text in [*ascii_uppercase, 'AAAAAAAA', 'AZ', 'QWERTYUI', 'ZZZZZZZZ']:
        assert m.valid(text) is True, text
    for text in ['', 'ABCDEFGHI', 'AAAAAAAAA', 'a', 'Aa', ' A', 'A ', 'A B',
                 'A1', 'A\\n', 'A\\tB', 'Ａ', 'É', 'Ω', '@', '[', 'A_B', 'A\\0']:
        assert m.valid(text) is False, repr(text)
