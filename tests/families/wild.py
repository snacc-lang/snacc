"""Random programs about numbers."""
import random
from suite import Case


class Wild:
    """A random program and, next to it, what it does: worked out while it is written down."""
    OPS = {'+': 3, '-': 3, '*': 4, '<': 2, '==': 2}
    def __init__(self, seed): self.r = random.Random(seed); self.count = 0; self.fns = []

    def number(self, names, d):
        """An expression of type int as text and as a function of the variables."""
        r = self.r
        if d == 0 or r.random() < .2:
            if names and r.random() < .7: n = r.choice(names); return n, lambda e: e[n]
            v = r.choice([0, 1, 2, 3, 7, 10, 255, 1000, r.randint(-50, 50)]); return str(v), lambda e: v
        k = r.random(); a, fa = self.number(names, d - 1); b, fb = self.number(names, d - 1)
        if k < .3: op = r.choice(['add', 'subtract', 'multiply', 'differ', 'both']); sign = {'add': '+%', 'subtract': '-%', 'multiply': '*%'}.get(op); return f'({a} {sign} {b})' if sign else f'bits.{op}({a}, {b})', lambda e: self.word(op, fa(e), fb(e))
        if k < .5: c, fc = self.truth(names, d - 1); return f'{{ {c} => {a}, {b} }}', lambda e: fa(e) if fc(e) else fb(e)
        if k < .6: return f'(Some({a}) is {{ Some(0) => {b}, Some(n) and n < 9 => n, _ => 4 }})', lambda e: (lambda v: fb(e) if v == 0 else v if v < 9 else 4)(fa(e))
        if k < .7 and self.fns:
            name, f = r.choice(self.fns); return f'{name}({a}, {b})', lambda e: f(fa(e), fb(e))
        if k < .8: return f'half({a})', lambda e: (lambda v: abs(v) // 2 * (1 if v >= 0 else -1))(fa(e))
        if k < .9: return f'pick(({a}, {b}))', lambda e: self.word('subtract', fb(e), fa(e))
        return f'xs_sum(&[{a}, {b}, 1])', lambda e: self.word('add', self.word('add', fa(e), fb(e)), 1)
    def truth(self, names, d):
        a, fa = self.number(names, d); b, fb = self.number(names, d); op = self.r.choice(['<', '<=', '>', '>=', '==', '!='])
        test = {'<': lambda x, y: x < y, '<=': lambda x, y: x <= y, '>': lambda x, y: x > y, '>=': lambda x, y: x >= y, '==': lambda x, y: x == y, '!=': lambda x, y: x != y}[op]
        if a.startswith('{'): a = f'({a})'  # a condition may not start with a block
        t, ft = f'{a} {op} {b}', lambda e: test(fa(e), fb(e))
        if d and self.r.random() < .4:
            u, fu = self.truth(names, d - 1); w = self.r.choice(['and', 'or'])
            return f'({t}) {w} not ({u})', lambda e: (ft(e) and not fu(e)) if w == 'and' else (ft(e) or not fu(e))
        return t, ft
    @staticmethod
    def word(op, a, b):
        v = {'add': a + b, 'subtract': a - b, 'multiply': a * b, 'differ': a ^ b, 'both': a & b}[op] & (1 << 64) - 1
        return v - (1 << 64) if v >> 63 else v

    def lines(self, names, vars, depth, loop):
        """Lines and a function that runs them; it gives 'break', 'continue', ('return', v) or None."""
        r, out, names = self.r, [], names[:]
        def new(): self.count += 1; return f'v{self.count}'
        for _ in range(r.randint(1, 4)):
            k = r.random()
            if k < .25:
                n = new(); t, f = self.number(names, 2); var = r.random() < .6; out.append((f'{"var " if var else ""}{n} := {t}', lambda e, n=n, f=f: e.__setitem__(n, f(e)))); names.append(n)
                if var: vars = vars + [n]
            elif k < .5 and vars: n = r.choice(vars); t, f = self.number(names, 2); out.append((f'{n} = {t}', lambda e, n=n, f=f: e.__setitem__(n, f(e))))
            elif k < .6 and vars: n = r.choice(vars); t, f = self.number(names, 1); out.append((f'bump(&var {n}, {t})', lambda e, n=n, f=f: e.__setitem__(n, self.word('add', self.word('multiply', e[n], 3), f(e)))))
            elif k < .75 and depth:
                c, fc = self.truth(names, 1); a, fa = self.lines(names, vars, depth - 1, loop); b, fb = self.lines(names, vars, depth - 1, loop)
                out.append((f'if {c} {{\n{a}\n}} else {{\n{b}\n}}', lambda e, fc=fc, fa=fa, fb=fb: fa(e) if fc(e) else fb(e)))
            elif k < .9 and depth:
                n = new(); a, fa = self.lines(names + [n], vars, depth - 1, True); times = r.randint(0, 4)
                def go(e, n=n, fa=fa, times=times):
                    for i in range(times):
                        e[n] = i; got = fa(e)
                        if got == 'break': break
                        if isinstance(got, tuple): return got
                out.append((f'for {n} in 0..{times} {{\n{a}\n}}', go))
            else:
                c, fc = self.truth(names, 1); how = r.choice(['return'] + ['break', 'continue'] * loop); t, f = self.number(names, 1)
                out.append((f'{c} => {how}{" " + t if how == "return" else ""}', lambda e, fc=fc, how=how, f=f: (('return', f(e)) if how == 'return' else how) if fc(e) else None))
        def run(e):
            for _, f in out:
                got = f(e)
                if got is not None: return got
        return '\n'.join(t for t, _ in out), run

    def function(self, i):
        body, go = self.lines(['a', 'b'], [], 3, False); last, f = self.number(['a', 'b'], 2)
        def call(a, b): e = dict(a=a, b=b); got = go(e); return got[1] if got else f(e)
        text = f'fn_{i} := (a: int, b: int) -> int {{\n{body}\n{last}\n}}'; self.fns.append((f'fn_{i}', call)); return text


def programs(seeds):
    pre = '''half := (n: int) -> int { n / 2 }
pick := (p: (int, int)) -> int { (a, b) := p, b -% a }
bump := (n: &var int, by: int) { n = n *% 3 +% by }
xs_sum := (xs: &List(int)) -> int {
    var out := 0
    for x in xs { out = out +% x }
    out
}
'''
    for seed in seeds:
        w = Wild(seed); text = pre + '\n'.join(w.function(i) for i in range(3))
        yield Case(f'random {seed}', {'main': text}, [(f'{n}({a}, {b})', '=', str(f(a, b))) for n, f in w.fns for a, b in ((0, 1), (7, -3), (1000, 12))], where='programs')
