"""Small finite checks for cases A, B and G. Run with python3 witnesses.py."""
from itertools import permutations, product
from collections import Counter


def replay():
    target = ("send X", "disconnect", "recover", "retry X")
    histories = [("send X", "retry X"), ("disconnect", "recover")] * 101
    counts = Counter(event for history in histories for event in history)
    assert all(counts[event] > 100 for event in target)
    assert target not in histories
    assert sum([1, 1, -1]) == sum([1])  # Reversal masks the duplicate.
    assert [1, 1, -1].count(1) != 1


def sorting():
    original = (("A", 2), ("B", 2), ("C", 1))
    legal = {original, (original[1], original[0], original[2])}
    weak = set()
    for result in product(original, repeat=3):
        if all(x[1] >= y[1] for x, y in zip(result, result[1:])):
            weak.add(result)
    assert (original[0], original[0], original[2]) in weak - legal
    assert {r for r in weak if Counter(r) == Counter(original)} == legal
    return len(weak - legal)


def export():
    expected = {"a": 1, "b": 2}
    legal = {(("a", "b"), (1, 2)), (("b", "a"), (2, 1))}
    accepted = set()
    for keys in permutations(expected):
        for row in product((1, 2), repeat=2):
            if dict(zip(keys, row)) == expected:
                accepted.add((keys, row))
    assert accepted == legal


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O to enable assertions")
    replay()
    export()
    print(f"A, B, G passed. B: {sorting()} invalid triples accepted by descending order alone.")
