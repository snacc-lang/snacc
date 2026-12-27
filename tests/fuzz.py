"""Random programs: what the compiled program prints must match an interpreter that shares no code with the compiler."""
import random, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

M = (1 << 64) - 1
RANK = {'||': 1, '&&': 2, '|': 3, '^': 4, '&': 5, '==': 6, '!=': 6, '<': 7, '<=': 7, '>': 7, '>=': 7, '<<': 8, '>>': 8, '+': 9, '-': 9, '*': 10, '/': 10, '%': 10}
signed = lambda x: x - (1 << 64) if x >> 63 else x
CONSTS = [0, 1, 2, 7, 8, 10, 127, 128, 129, 255, 256, 4096, 2**31 - 1, 2**31, 2**32, 2**63 - 1]

PRINT = '''var out[24];
fn show(n) { let i = 0; while i < 16 { let d = n >> (60 - i * 4) & 15; if d > 9 { $(out + i) = d + 87; } else { $(out + i) = d + '0'; } i = i + 1; }
  $(out + 16) = 10; sys(1, 1, out, 17, 0, 0, 0); }
'''


def apply(op, a, b):
    x, y = signed(a), signed(b)
    if op == '/': q = abs(x) // abs(y); return (q if (x < 0) == (y < 0) else -q) & M
    if op == '%': r = abs(x) % abs(y); return (r if x >= 0 else -r) & M
    return {'|': lambda: a | b, '^': lambda: a ^ b, '&': lambda: a & b, '==': lambda: a == b, '!=': lambda: a != b,
            '<': lambda: x < y, '<=': lambda: x <= y, '>': lambda: x > y, '>=': lambda: x >= y, '<<': lambda: a << (b & 63),
            '>>': lambda: a >> (b & 63), '+': lambda: a + b, '-': lambda: a - b, '*': lambda: a * b}[op]() & M


class Program:
    def __init__(self, seed):
        self.r = random.Random(seed)
        self.globals = {f'g{i}': 0 for i in range(3)}
        self.memory = bytearray(64)
        self.fns = []
        for i in range(3): self.fns.append(self.function(i))

    def function(self, i):
        params = [f'p{k}' for k in range(self.r.randint(0, 3))]
        self.names, self.depth, self.loops, self.known = params[:], 0, 0, len(self.fns)
        return f'f{i}', params, self.block(self.r.choice([4, 9, 24])), self.expr(3)

    def expr(self, d):
        r = self.r
        if d == 0 or r.random() < .2:
            k = r.random()
            if k < .5 and self.names: return ('var', r.choice(self.names))
            if k < .65: return ('var', r.choice(list(self.globals)))
            return ('num', r.choice(CONSTS) if r.random() < .7 else r.getrandbits(r.choice([6, 12, 40])))
        k = r.random()
        if k < .08: return ('neg', self.expr(d - 1))
        if k < .16: return ('not', self.expr(d - 1))
        if k < .24: return ('word', self.expr(d - 1))
        if k < .32: return ('byte', self.expr(d - 1))
        if k < .38 and self.known:
            n = r.randrange(self.known)
            return ('call', n, [self.expr(d - 1) for _ in self.fns[n][1]])
        op = r.choice(list(RANK))
        b = self.expr(d - 1)
        if op in '/%': b = ('bin', '|', ('bin', '&', b, ('num', 1023)), ('num', 1))
        return ('bin', op, self.expr(d - 1), b)

    def block(self, n):
        self.depth += 1; held = len(self.names); out = []
        for _ in range(n):
            k = self.r.random()
            if k < .35:
                e = self.expr(3); name = f'v{len(self.names)}_{self.depth}'; self.names.append(name); out.append(('let', name, e))
            elif k < .6:
                own = [x for x in self.names if x[0] != 'i']
                out.append(('set', self.r.choice(own + list(self.globals)), self.expr(3)))
            elif k < .7: out.append(('putw', self.expr(2), self.expr(2)))
            elif k < .8: out.append(('putb', self.expr(2), self.expr(2)))
            elif k < .92 and self.depth < 3: out.append(('if', self.expr(2), self.block(3), self.block(2) if self.r.random() < .5 else None))
            elif self.depth < 3 and self.loops < 2:
                self.loops += 1; i = f'i{self.loops}'; self.names.append(i)
                out.append(('loop', i, self.r.randint(1, 4), self.block(3), self.expr(1) if self.r.random() < .4 else None))
        del self.names[held:]; self.depth -= 1
        return out

    # Source text. Parentheses are left out where precedence allows it.
    def show(self, e, least=0):
        k = e[0]
        if k == 'var': return e[1]
        if k == 'num': return hex(e[1]).upper().replace('X', 'x') if e[1] % 3 == 0 else str(e[1])
        if k == 'neg': return '-' + self.show(e[1], 11)
        if k == 'not': return '!' + self.show(e[1], 11)
        if k == 'word': return f'@(mem + ({self.show(e[1], 5)} & 7) * 8)'
        if k == 'byte': return f'$(mem + ({self.show(e[1], 5)} & 63))'
        if k == 'call': return f'f{e[1]}({", ".join(self.show(a) for a in e[2])})'
        rank = RANK[e[1]]; s = f'{self.show(e[2], rank)} {e[1]} {self.show(e[3], rank + 1)}'
        return f'({s})' if rank < least else s

    def lines(self, body):
        for s in body:
            k = s[0]
            if k == 'let': yield f'let {s[1]} = {self.show(s[2])};'
            elif k == 'set': yield f'{s[1]} = {self.show(s[2])};'
            elif k == 'putw': yield f'@(mem + ({self.show(s[1], 5)} & 7) * 8) = {self.show(s[2])};'
            elif k == 'putb': yield f'$(mem + ({self.show(s[1], 5)} & 63)) = {self.show(s[2])};'
            elif k == 'if':
                yield f'if {self.show(s[1])} {{'; yield from self.lines(s[2]); yield '}'
                if s[3] is not None: yield 'else {'; yield from self.lines(s[3]); yield '}'
            else:
                yield f'let {s[1]} = 0; while {s[1]} < {s[2]} {{ {s[1]} = {s[1]} + 1;'; yield from self.lines(s[3])
                if s[4]: yield f'if {self.show(s[4])} {{ break; }}'
                yield '}'

    def source(self):
        out = [PRINT, 'var mem[64];', *[f'var {g};' for g in self.globals]]
        for name, params, body, last in self.fns:
            out += [f'fn {name}({", ".join(params)}) {{', *self.lines(body), f'return {self.show(last)}; }}']
        args = lambda ps: ', '.join(str(i * 77 + 5) for i in range(len(ps)))
        out += ['fn main() {', *[f'show({n}({args(p)}));' for n, p, _, _ in self.fns], *[f'show({g});' for g in self.globals],
                'let i = 0; while i < 8 { show(@(mem + i * 8)); i = i + 1; } return 0; }']
        return '\n'.join(out).encode()

    # The reference.
    def value(self, e, env):
        k = e[0]
        if k == 'var': return env[e[1]] if e[1] in env else self.globals[e[1]]
        if k == 'num': return e[1]
        if k == 'neg': return -self.value(e[1], env) & M
        if k == 'not': return int(self.value(e[1], env) == 0)
        if k == 'word': i = (self.value(e[1], env) & 7) * 8; return int.from_bytes(self.memory[i:i + 8], 'little')
        if k == 'byte': return self.memory[self.value(e[1], env) & 63]
        if k == 'call': return self.call(e[1], [self.value(a, env) for a in e[2]])
        if e[1] == '&&': return int(self.value(e[2], env) != 0 and self.value(e[3], env) != 0)
        if e[1] == '||': return int(self.value(e[2], env) != 0 or self.value(e[3], env) != 0)
        a = self.value(e[2], env)
        return apply(e[1], a, self.value(e[3], env))

    def do(self, body, env):
        for s in body:
            k = s[0]
            if k == 'let': env[s[1]] = self.value(s[2], env)
            elif k == 'set':
                v = self.value(s[2], env)
                if s[1] in env: env[s[1]] = v
                else: self.globals[s[1]] = v
            elif k == 'putw': i = (self.value(s[1], env) & 7) * 8; self.memory[i:i + 8] = self.value(s[2], env).to_bytes(8, 'little')
            elif k == 'putb': i = self.value(s[1], env) & 63; self.memory[i] = self.value(s[2], env) & 255
            elif k == 'if': self.do(s[2] if self.value(s[1], env) else s[3] or [], env)
            else:
                env[s[1]] = 0
                while env[s[1]] < s[2]:
                    env[s[1]] += 1; self.do(s[3], env)
                    if s[4] and self.value(s[4], env): break

    def call(self, n, args):
        _, params, body, last = self.fns[n]
        env = dict(zip(params, args)); self.do(body, env)
        return self.value(last, env)

    def expected(self):
        got = [self.call(n, [i * 77 + 5 for i in range(len(f[1]))]) for n, f in enumerate(self.fns)] + list(self.globals.values())
        got += [int.from_bytes(self.memory[i:i + 8], 'little') for i in range(0, 64, 8)]
        return ''.join(f'{v:016x}\n' for v in got).encode()


def trial(tool, seed, where):
    p = Program(seed); source = p.source()
    built = subprocess.run([tool], input=source, capture_output=True, timeout=5)
    if built.returncode: return f'seed {seed}: does not compile: {built.stderr.decode(errors="replace")}'
    exe = Path(where) / f'{Path(tool).name}.{seed}'
    exe.write_bytes(built.stdout); exe.chmod(0o755)
    try: got = subprocess.run([exe], capture_output=True, timeout=5)
    except subprocess.TimeoutExpired: return f'seed {seed}: hangs'
    exe.unlink()
    if got.returncode or got.stdout != p.expected(): return f'seed {seed}: exit {got.returncode}, wrong output'


def main():
    tool, first, count = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
    with tempfile.TemporaryDirectory() as where, ThreadPoolExecutor(4) as pool:
        bad = [b for b in pool.map(lambda s: trial(tool, s, where), range(first, first + count)) if b]
    print(f'{tool}: {count} programs, {len(bad)} wrong'); print('\n'.join(bad[:5]))
    sys.exit(bool(bad))


if __name__ == '__main__': main()
