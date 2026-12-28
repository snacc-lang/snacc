"""The tests of a program: what a claim that does not hold says, and one world for each test."""
import kinds
from kinds import BYTE, INT, LIST, SHARED, TEXT, Any, Named, Ref, Text, inside, plain, replace
from parse.tree import Node
from body.built import built
from .built import COMPARE
from .scope import Scope
from .values import *
from . import Runner, World
from check import CORE

COMPARES = {*COMPARE, '==', '!='}


class Failed(Exception):
    def __init__(self, said): self.said = said


def printable(t, seen):
    """Whether all of a value can be shown: a function cannot, nor an any without text()."""
    t = plain(t)
    if isinstance(t, Ref): return printable(t.of, seen)
    if t in seen: return True
    seen.add(t)
    if isinstance(t, kinds.Group): return all(printable(x, seen) for x in t.types)
    if isinstance(t, Any): return says(t)
    if not isinstance(t, Named): return False
    if t.decl in (INT, BYTE, TEXT): return True
    if t.decl in (LIST, SHARED): return printable(t.args[0], seen)
    return says(t) or all(printable(x, seen) for x in inside(t.decl, t.args))


def serves(m, t):
    """Whether the block of a function is for a type like this one."""
    if not m.block: return True
    by = {n: a for (n, _), a in zip(m.block.of, t.args)}
    if isinstance(m.block, kinds.Block) and not kinds.alike(replace(m.block.me, by), t): return False
    home = m.block.home
    return all(able(by[n], home.face(x, by)) for n, bounds in m.block.node.of for x in bounds)
def able(t, face):
    t = plain(t); face.decl.home.fill(face.decl)
    for name in face.decl.members:
        if name == 'copy': continue
        m = t.decl.members.get(name) if t.decl.home else built(CORE, t, name)
        if not m or t.decl.home and not serves(m, t): return False
    return True
def says(t):
    m = t.decl.members.get('text')
    return bool(m) and serves(m, t) and m.how == '&' and not m.type.params and plain(m.type.gives) == Text


ESCAPED = {10: b'\\n', 9: b'\\t', 34: b'\\"', 92: b'\\\\', 123: b'\\{', 125: b'\\}'}
def quoted(t): return b'"' + b''.join(ESCAPED.get(c) or (b'\\x%02X' % c if c < 32 else bytes([c])) for c in t) + b'"'


class Tester(Runner):
    """Walks a test. A line that has to hold ends it when it does not."""
    def __init__(self, world, home, source=None):
        super().__init__(world, home)
        if source is not None: world.source = source

    # Source text. A position is a line and a column, both from 1.
    def offset(self, place): return self.world.source[self.home][0][place[0] - 1] + place[1] - 1
    def whole(self, e):
        """The span of an expression with the parentheses that open or close it."""
        text = self.world.source[self.home][1]; start, end = (self.offset(p) for p in e.span)
        depth = least = 0; quote = ''; i = start
        while i < end:
            c = text[i]
            if quote: i += c == '\\'; quote = '' if c == quote else quote
            elif c in '"\'': quote = c
            elif c == '(': depth += 1
            elif c == ')': depth -= 1; least = min(least, depth)
            i += 1
        for _ in range(-least): start = text.rindex('(', 0, start)
        for _ in range(depth - least): end = text.index(')', end) + 1
        return start, end
    def written(self, e):
        start, end = self.whole(e)
        return ' '.join(x for x in (l.lstrip(' \t').rstrip(' \t\r') for l in self.world.source[self.home][1][start:end].split('\n')) if x)
    def header(self, e):
        starts, text = self.world.source[self.home]; start, end = self.whole(e)
        n = max(i for i, s in enumerate(starts) if s <= start) + 1; line = text[starts[n - 1]:].split('\n')[0]
        column = start - starts[n - 1]; wide = max(1, min(end - starts[n - 1], len(line)) - column)
        under = ''.join('\t' if c == '\t' else ' ' for c in line[:column]) + '^' * wide
        return f'{self.home.name}.sn:{n}:{column + 1}: this does not hold\n  {n} | {line}\n  {" " * len(str(n))} | {under}\n'.encode()

    # Showing.
    def literal(self, e):
        if e.kind in ('number', 'character', 'kind'): return True
        if e.kind == 'text': return len(e.value) == 1
        if e.kind == 'list': return all(map(self.literal, e.items))
        if e.kind == 'group': return all(self.literal(x) for _, x in e.items)
        if e.kind == 'part': return 'decl' in e.parts
        return e.kind == 'call' and 'decl' in e.parts and all(self.literal(x) for _, x in e.items)
    def shown(self, e, v):
        if self.literal(e) or not printable(e.seen, set()): return b''
        return f'  {self.written(e)} is '.encode() + self.show(v, e.seen) + b'\n'
    def show(self, v, t):
        t = plain(t)
        if isinstance(t, Ref): return self.show(v, t.of)
        if isinstance(t, Named):
            if t.decl in (INT, BYTE): return str(int(at(v))).encode()
            if t.decl is TEXT: return quoted(at(v))
            if t.decl is SHARED: return self.show(at(v).value, t.args[0])
            if t.decl is LIST: return b'[' + b', '.join(self.show(x, t.args[0]) for x in at(v)) + b']'
        if isinstance(t, (Named, Any)) and says(t): return self.method(v, 'text', [])
        v = at(v)
        if isinstance(v, bool): return str(v).encode()
        if isinstance(t, kinds.Group): return self.many(t.names, v.values, t.types)
        by = {n: a for (n, _), a in zip(t.decl.of, t.args)}
        return v.name.encode() + (self.many(v.names, v.values, [replace(x, by) for x in t.decl.kinds[v.name][1]]) if v.values else b'')
    def many(self, names, values, types):
        return b'(' + b', '.join((f'{n} = '.encode() if n else b'') + self.show(v, t) for n, v, t in zip(names or [''] * len(values), values, types)) + b')'

    # Claims.
    def holds(self, line, scope): self.claim(line, Scope(scope), self.header(line))
    def bare(self, e): return self.bare(e.of) if e.kind == 'parens' else e
    def fail(self, said): raise Failed(said)
    def claim(self, e, scope, said):
        if e.kind == 'parens': self.claim(e.of, scope, said)
        elif e.kind == 'and':
            for side in (self.bare(e.a), self.bare(e.b)):
                self.claim(side, scope, said if side.kind == 'and' else said + f'  {self.written(side)} does not hold\n'.encode())
        elif e.kind == 'not': self.denied(self.bare(e.a), scope, said)
        elif e.kind == 'fits':
            v = self.looked(e.value, scope); found = {}
            if not self.fits(e.pattern, v, found): self.fail(said + self.shown(e.value, v))
            scope.names.update(found)
        elif e.kind == 'operator' and e.op in COMPARES:
            a, b = at(self.value(e.a, scope)), at(self.value(e.b, scope))
            if not self.operate(e.op, a, b): self.fail(said + self.shown(e.a, a) + self.shown(e.b, b))
        elif not self.test(e, scope): self.fail(said)
    def denied(self, e, scope, said):
        if e.kind == 'operator' and e.op in COMPARES:
            a, b = at(self.value(e.a, scope)), at(self.value(e.b, scope))
            if self.operate(e.op, a, b): self.fail(said + self.shown(e.a, a) + self.shown(e.b, b))
        elif e.kind == 'fits':
            v = self.looked(e.value, scope)
            if self.fits(e.pattern, v, {}): self.fail(said + self.shown(e.value, v))
        elif self.test(e, Scope(scope)): self.fail(said + f'  {self.written(e)} is True\n'.encode())


def source(text):
    starts = [0]
    for line in text.split('\n'): starts.append(starts[-1] + len(line) + 1)
    return starts, text


def run(loaded, files, wanted):
    """Runs the tests of every file whose name holds `wanted`: what is printed, and the exit code."""
    out, passed, failed = [], 0, 0
    for name in files:
        if name == 'core': continue
        home = loaded[name]; sources = {f: source(files[f.name]) for f in loaded.values()}
        for n in home.tree.items:
            if n.kind != 'test' or wanted.encode() not in n.name: continue
            try: Tester(World(), home, sources).block(n.body, Scope(None)); passed += 1; continue
            except Failed as f: said = f.said
            except Stop as s: said = f'stopped: {s.text} [{s.code}]\n'.encode()
            except Exit as e: said = f'it ended the program with code {e.code}\n'.encode()
            failed += 1; out.append(f'failed: {name}.sn "'.encode() + n.name + b'"\n' + said)
    out.append(f'{passed} passed, {failed} failed\n'.encode())
    return b''.join(out), int(failed > 0)
