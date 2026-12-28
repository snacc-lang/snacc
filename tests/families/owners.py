"""Random programs about who owns a text."""
from suite import Case


class Owner:
    """Random programs about texts and lists of texts: moved, copied, taken apart, left early. Python values play along."""
    PRE = """Box = Full(List(Text), Text) | Both(Box, Box) | Empty
fill = (xs: List(Text), t: Text) -> Box { xs.size() == 0 => Empty, Full(xs, t) }
spill = (b: Box) -> List(Text) {
    b is {
        Full(xs, t) => {
            var out = xs.copy()
            out.push!(t)
            out
        }
        Both(a, b2) => {
            var out = spill(a.copy())
            loop t in spill(b2.copy()) { out.push!(t) }
            out
        }
        Empty => []
    }
}
first = (xs: List(Text)) -> Option(Text) { xs.get(0) }
add! = (xs: &var List(Text), t: Text) { xs.push!(t) }
whole = (xs: &List(Text)) -> Text {
    var out = ""
    loop x in xs { out := "{out}{x};" }
    out
}
"""
    def __init__(self, seed): self.r, self.count = __import__('random').Random(seed), 0
    def new(self, c): self.count += 1; return f'{c}{self.count}'
    def text(self, e, deep=2):
        """An expression for a text and how to work it out; it may leave the function, which gives None."""
        r, ts, ls = self.r, [n for n in e if n[0] == 't'], [n for n in e if n[0] == 'l']; k = r.random()
        if k < .3 and ts: n = r.choice(ts); return n, lambda v: v[n]
        if k < .5 and deep: a, fa = self.text(e, deep - 1); b, fb = self.text(e, deep - 1); return f'"{{{a}}}{{{b}}}"', lambda v: fa(v) + fb(v)
        if k < .6 and ls: n = r.choice(ls); return f'whole(&{n})', lambda v: ''.join(x + ';' for x in v[n])
        if k < .7 and deep:
            l, fl = self.list(e, deep - 1)
            def go(v):
                got = fl(v)
                if not got: raise Left
                return got[0]
            return f'first({l})?', go
        if k < .8 and deep: a, fa = self.text(e, deep - 1); return f'{{ {a}.size() > 2 => {a}.part(0, 2), "s" }}', lambda v: fa(v)[:2] if len(fa(v)) > 2 else 's'
        w = r.choice(['a', 'bc', '', 'def']); n = r.randint(0, 99); return f'"{w}{{{n}}}"', lambda v: f'{w}{n}'
    def list(self, e, deep=2):
        r, ls = self.r, [n for n in e if n[0] == 'l']; k = r.random()
        if k < .3 and ls: n = r.choice(ls); return f'{n}.copy()', lambda v: v[n][:]
        if k < .5 and deep:
            l, fl = self.list(e, deep - 1); t, ft = self.text(e, deep - 1)
            def go(v): xs = fl(v); s = ft(v); return xs + [s] if xs else []
            return f'spill(fill({l}, {t}))', go
        if k < .65 and deep:
            a, fa = self.list(e, deep - 1); b, fb = self.list(e, deep - 1); x, y = self.new('p'), self.new('p')
            return f'{{ ({x}, {y}) = ({a}, {b}), spill(Both(fill({x}, "x"), fill({y}, "y"))) }}', lambda v: (lambda p, q: (p + ['x'] if p else []) + (q + ['y'] if q else []))(fa(v), fb(v))
        items = [self.text(e, max(0, deep - 1)) for _ in range(r.randint(1, 3))]
        return '[' + ', '.join(t for t, _ in items) + ']', lambda v: [f(v) for _, f in items]
    def lines(self, e, deep, loop):
        """Lines and a function that runs them. Lists named here are `var`s, and one that moves is filled again at once."""
        r, e, out = self.r, e[:], []
        for _ in range(r.randint(2, 5)):
            k = r.random(); ls = [n for n in e if n[0] == 'l']
            if k < .25: n = self.new('t'); t, f = self.text(e); out.append((f'{n} = {t}', lambda v, n=n, f=f: v.__setitem__(n, f(v)))); e.append(n)
            elif k < .45 or not ls: n = self.new('l'); t, f = self.list(e); out.append((f'var {n} = {t}', lambda v, n=n, f=f: v.__setitem__(n, f(v)))); e.append(n)
            elif k < .55: n = r.choice(ls); t, f = self.text(e); out.append((f'add!(&var {n}, {t})', lambda v, n=n, f=f: (lambda s: v[n].append(s))(f(v))))
            elif k < .65:
                n, m = r.choice(ls), self.new('l'); t, f = self.list([x for x in e if x != n])
                def go(v, n=n, m=m, f=f): v[m] = v[n]; v[n] = f(v)
                out.append((f'var {m} = {n}\n{n} := {t}', go)); e.append(m)
            elif k < .7: n = r.choice(ls); out.append((f'_ = {n}.pop!()', lambda v, n=n: (v[n] and v[n].pop(), None)[1]))
            elif k < .82 and deep:
                n = r.choice(ls); s = r.randint(0, 3); a, fa = self.lines(e, deep - 1, loop); b, fb = self.lines(e, deep - 1, loop)
                out.append((f'if {n}.size() > {s} {{\n{a}\n}} else {{\n{b}\n}}', lambda v, n=n, s=s, fa=fa, fb=fb: (fa if len(v[n]) > s else fb)(v)))
            elif k < .94 and deep:
                x = self.new('t'); l, fl = self.list(e); a, fa = self.lines(e + [x], deep - 1, True)
                def go(v, x=x, fl=fl, fa=fa):
                    for one in fl(v):
                        v[x] = one; got = fa(v)
                        if got == 'break': break
                        if isinstance(got, tuple): return got
                out.append((f'loop {x} in ({l}) {{\n{a}\n}}', go))
            else:
                n = r.choice(ls); how = r.choice(['return'] + ['break', 'continue'] * loop); t, f = self.text(e); s = r.randint(1, 4)
                out.append((f'{n}.size() == {s} => {how}{f" Some({t})" if how == "return" else ""}', lambda v, n=n, s=s, how=how, f=f: (('return', f(v)) if how == 'return' else how) if len(v[n]) == s else None))
        def run(v):
            for _, f in out:
                got = f(v); v['steps'] = v.get('steps', 0) + 1
                if v['steps'] > 400 or any(len(x) > 60 or isinstance(x, list) and any(len(y) > 60 for y in x) for x in v.values() if not isinstance(x, int)): raise Big
                if got is not None: return got
        return '\n'.join(t for t, _ in out), run
    def function(self, i):
        body, go = self.lines(['t0'], 3, False); last, f = self.text(['t0'])
        def call(a):
            v = {'t0': a}
            try: got = go(v); return got[1] if got else f(v)
            except Left: return None
        return f'own_{i} = (t0: Text) -> Option(Text) {{\n{body}\nSome({last})\n}}', call
class Left(Exception): pass
class Big(Exception):
    """A program whose values keep growing. Texts that double in a loop would fill the memory of the machine, so it is left out."""


def owners(seeds):
    for seed in seeds:
        w = Owner(seed); fns = [w.function(i) for i in range(2)]; quoted = lambda x: 'None' if x is None else f'Some("{x}")'
        try: asks = [(f'own_{i}("{a}")', '=', quoted(f(a))) for i, (_, f) in enumerate(fns) for a in ('', 'xyz')]
        except Big: continue
        yield Case(f'owner {seed}', {'main': Owner.PRE + '\n'.join(t for t, _ in fns)}, asks, where='owners')
