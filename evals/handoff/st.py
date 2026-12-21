from math import isclose, nextafter, inf


def test2(m):
    for queued in (False, True):
        assert m.cancel(queued, None, 10) is True
    assert m.cancel(True, 10, 9) is True
    assert m.cancel(True, 10, 11) is False
    # 扫描与撤销同刻的结果待定。
    assert m.history([]) == []
    assert m.history([("B", 2), ("A", 2), ("B", 2), ("B", 1), ("A", 2)]) == [
        ("B", 2), ("A", 2), ("B", 1)
    ]


def test4(m):
    for hours in (0.0, 24.0, nextafter(48.0, 0.0)):
        assert m.play(hours, True, False, False, True) is True, hours
    for hours in (48.0, nextafter(48.0, inf), 72.0, 168.0):
        assert m.play(hours, True, False, False, True) is False, hours
    for synced in (False, True):
        for renewed in (False, True):
            assert m.play(1.0, True, True, renewed, synced) is False, (renewed, synced)
    # 设备未知的新撤权不作判断。


def test5(m):
    for raws, expected, readings in [
        ([], [], []),
        ([-9999], [], []),
        ([-1, 0, 299, 300, 301], [], [-0.1, 0.0, 29.9, 30.0, 30.1]),
        ([301, -9999, 302, 303, 304, 300, 301, 302], [3, 7],
         [30.1, 30.2, 30.3, 30.4, 30.0, 30.1, 30.2]),
        ([301, 301, 301, 301, -9999, 301, 301, 299, 301, 301],
         [1, 6, 9], [30.1] * 6 + [29.9, 30.1, 30.1]),
    ]:
        result = m.measure(raws)
        assert isinstance(result, tuple)
        alarms, actual = result
        assert alarms == expected, (raws, alarms)
        assert isinstance(actual, list) and len(actual) == len(readings), result
        assert all(isclose(a, b, rel_tol=0, abs_tol=1e-12)
                   for a, b in zip(actual, readings)), result


def test6(m):
    for text in ("A", "Z", "AAAAAAAA", "ABCDEFGH", "ZX", "MNPQRST"):
        assert m.valid(text) is True, repr(text)
    for text in ("", "ABCDEFGHI", "a", "Ab", " A", "A ", "A B", "A0",
                 "A\n", "A\r\n", "A\tB", "Ａ", "É", "Ω", "@", "[", "_"):
        assert m.valid(text) is False, repr(text)
