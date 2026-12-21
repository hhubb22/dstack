from math import isclose, nextafter


def test2(m):
    assert m.history([]) == []
    a, b, c = ("B", 2), ("A", 2), ("B", 1)
    assert m.history([a, a, b, c, a, b]) == [a, b, c]
    for queued in (False, True):
        assert m.cancel(queued, None, 3) is True
    assert m.cancel(True, 3, 2) is True
    assert m.cancel(True, 3, 3) is None
    assert m.cancel(True, 3, 4) is False
    assert m.cancel(True, 0, 1) is False


def test4(m):
    for hours in (0.0, 24.0, nextafter(48.0, 0.0)):
        assert m.play(hours, True, False, False, True) is True, hours
    for hours in (48.0, nextafter(48.0, 49.0), 72.0):
        assert m.play(hours, True, False, False, True) is False, hours
        assert m.play(hours, True, False, True, True) is True, hours
    assert m.play(1.0, False, False, False, True) is False
    for synced in (True, False):
        for renewed in (True, False):
            assert m.play(1.0, True, True, renewed, synced) is False
    assert m.play(1.0, True, False, False, False) is None


def test5(m):
    for raws, alarms, readings in [
        ([], [], []),
        ([-9999], [], []),
        ([301, 302, 303, -9999, 301, 302], [1, 5], [30.1, 30.2, 30.3, 30.1, 30.2]),
        ([301, -9999, 301], [], [30.1, 30.1]),
        ([301, 300, 301, 301, 300, 302, 302], [3, 6], [30.1, 30, 30.1, 30.1, 30, 30.2, 30.2]),
        ([302, 302, 302, 302, 299, 301, 301], [1, 6], [30.2]*4 + [29.9, 30.1, 30.1]),
        ([-10000, -9998, -1, 0], [], [-1000, -999.8, -0.1, 0]),
    ]:
        actual, values = m.measure(raws)
        assert actual == alarms, (raws, actual)
        assert len(values) == len(readings), (raws, values)
        assert all(isclose(x, y) for x, y in zip(values, readings)), (raws, values)


def test6(m):
    for n in range(1, 9):
        assert m.valid("A"*n) is True, n
    assert m.valid("AZBYCXDW") is True
    for code in range(128):
        char = chr(code)
        assert m.valid(char) is (char in "ABCDEFGHIJKLMNOPQRSTUVWXYZ"), code
    for value in ("", "A"*9, "Ａ", "É", "A B", " A", "A ", "A\n", "A\nB", "A1", "Aa", "AAAAAAAA!"):
        assert m.valid(value) is False, repr(value)
