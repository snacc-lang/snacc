"""Choices that are complete or not."""
import itertools, random
from suite import Case


def choices():
    """Random choices over random types. Whether they are complete is decided by trying every value."""
    r = random.Random(3)
    def kinds(): return [(f'K{i}', [r.choice(['bool', 'Side']) for _ in range(r.randint(0, 2))]) for i in range(r.randint(1, 3))]
    for n in range(1200):
        ks = kinds(); alts = {'bool': [('True', []), ('False', [])], 'Side': [('Left', []), ('Right', ['bool'])], 'T': ks}
        def every(t): return [(k, vs) for k, parts in alts[t] for vs in itertools.product(*map(every, parts))]
        def pattern(t, d=0):
            if r.random() < (.12 if d == 0 else .35): return None
            if r.random() < .15: return ('|', [pattern(t, 3) or None for _ in range(2)])
            k, parts = r.choice(alts[t]); return k, [pattern(p, d + 1) for p in parts]
        def fits(p, v):
            if p is None: return True
            if p[0] == '|': return any(fits(q, v) for q in p[1])
            return p[0] == v[0] and all(map(fits, p[1], v[1]))
        def write(p, top=True):
            if p is None: return '_'
            if p[0] == '|': return ' | '.join(write(q, False) for q in p[1])
            return p[0] + (f'({", ".join(map(write, p[1]))})' if p[1] else '')
        def literal(v): return v[0] + (f'({", ".join(map(literal, v[1]))})' if v[1] else '')
        ps = [pattern('T') for _ in range(r.randint(1, 5))]
        if r.random() < .5: ps.append(None)
        values, left, dead = every('T'), every('T'), None
        for i, p in enumerate(ps):
            if not any(fits(p, v) for v in left): dead = i; break
            left = [v for v in left if not fits(p, v)]
        types = 'Side := Left | Right(bool)\nT := ' + ' | '.join(k + (f'({", ".join(ps_)})' if ps_ else '') for k, ps_ in ks) + (' | Spare' if len(ks) == 1 else '')
        if len(ks) == 1: 
            spare = ('Spare', ()); values = values + [spare]; ks.append(('Spare', [])); left = values; dead = None
            for i, p in enumerate(ps):
                if not any(fits(p, v) for v in left): dead = i; break
                left = [v for v in left if not fits(p, v)]
        body = 'f := (t: T) -> int {\n    t is {\n' + ''.join(f'        {write(p)} => {i}\n' for i, p in enumerate(ps)) + '    }\n}'
        c = Case(f'random {n}', {'main': types + '\n' + body}, where='choices')
        if dead is not None: c.refused, c.line = 'match.never', 5 + dead
        elif left: c.refused = 'match.missing'
        else: c.asks = [(f'f({literal(v)})', '=', str(next(i for i, p in enumerate(ps) if fits(p, v)))) for v in values]
        yield c
