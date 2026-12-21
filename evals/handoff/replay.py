"""Run with Python 3.10+ without -O, from this directory."""
import types
import ni, si, nt, st, nn, ss, oracle

def mutations(m):
    yield 2, "queue", "cancel", lambda q,s,t: False if q else m.cancel(q,s,t)
    yield 2, "global", "history", lambda events: list({e[1]: e for e in events}.values())
    yield 2, "replay", "history", list
    yield 4, "expiry", "play", lambda h,d,r,n,s: m.play(47.9 if h==48 else h,d,r,n,s)
    yield 4, "renew", "play", lambda h,d,r,n,s: True if n else m.play(h,d,r,n,s)
    yield 5, "units", "measure", lambda rs: m.measure([r*10 if r!=-9999 else r for r in rs])
    yield 5, "zero", "measure", lambda rs: m.measure([0 if r==-9999 else r for r in rs])
    yield 5, "greater_equal", "measure", lambda rs: (m.measure([301 if r==300 else r for r in rs])[0],m.measure(rs)[1])
    yield 6, "strip", "valid", lambda t: m.valid(t.strip())
    yield 6, "truncate", "valid", lambda t: m.valid(t[:8])
    # Diagnostic probes only. None is a harness convention, not a product promise.
    yield 2, "pending_tie", "cancel", lambda q,s,t: True if s==t else m.cancel(q,s,t)
    yield 4, "pending_offline", "play", lambda h,d,r,n,s: True if m.play(h,d,r,n,s) is None else m.play(h,d,r,n,s)

if not __debug__:
    raise RuntimeError("Enable assertions")
for m in (ni, si):
    failures = oracle.check(m)
    print(m.__name__, 'oracle failures', failures)
    assert not failures
    for t in (nt, st, nn, ss):
        for i in (2,4,5,6):
            getattr(t, 'test'+str(i))(m)
        survivors = []
        for i, name, fn, f in mutations(m):
            mutant = types.SimpleNamespace(**dict(vars(m), **{fn:f}))
            assert oracle.check(mutant), name
            try:
                getattr(t,'test'+str(i))(mutant)
            except AssertionError:
                continue
            survivors.append(name)
        print(m.__name__, t.__name__, 'survivors', survivors)
        if t in (nt, st):
            assert set(survivors) <= {"pending_tie", "pending_offline"}
        else:
            assert not survivors
