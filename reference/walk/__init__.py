"""Walks a checked tree, block by block. Each concern of Runner is a file beside this one."""
from .calls import Calls
from .expressions import Expressions
from .fits import Fitting
from .places import Places
from .scope import Scope
from .values import *


class World:
    """One run: values of files, worked out when first needed, and a limit on steps."""
    def __init__(self, steps=None): self.values, self.steps = {}, steps
    def of(self, file, name):
        if (file, name) not in self.values: self.values[file, name] = Runner(self, file).value(file.values[name].value, Scope(None))
        return self.values[file, name]


class Runner(Places, Expressions, Fitting, Calls):
    def __init__(self, world, home): self.world, self.home = world, home

    def block(self, node, up):
        scope, value = Scope(up), UNIT
        for line in node.lines:
            k, value = line.kind, UNIT
            if self.world.steps is not None:
                self.world.steps -= 1
                if self.world.steps < 0: raise Stop('steps', 'this program does not end')
            if k == 'arm':
                inner = Scope(scope)
                if self.test(line.test, inner): return self.value(line.value, inner)
            elif k == 'define':
                v = self.looked(line.value, scope) if line.left.kind not in ('bind', 'any') else self.value(line.value, scope); found = {}
                if not self.fits(line.left, v, found): return self.value(line.otherwise, scope)
                scope.names.update(found)
            elif k == 'variable': scope.names[line.name] = self.value(line.value, scope)
            elif k == 'change': self.change(line, scope)
            elif k == 'if':
                while line:
                    inner = Scope(scope)
                    if self.test(line.test, inner): self.block(line.body, inner); break
                    line = line.other
                    if line and line.kind == 'block': self.block(line, scope); break
            elif k in ('loop', 'each'): self.loop(line, scope)
            elif line.parts.get('holds'): self.holds(line, scope)
            else: value = self.value(line, scope)
        return value

    def change(self, line, scope): v = self.value(line.value, scope); self.place(line.place, scope).set(v)

    def loop(self, line, scope):
        def once(inner):
            try: self.block(line.body, inner)
            except Continue: pass
        try:
            if line.kind == 'loop':
                while True:
                    inner = Scope(scope)
                    if line.test and not self.test(line.test, inner): return
                    once(inner)
            for x in self.walk(line.over, scope): found = {}; self.fits(line.left, x, found); once(Scope(scope, found))
        except Break: pass

    def walk(self, e, scope):
        if e.kind == 'range': return range(at(self.value(e.a, scope)), at(self.value(e.b, scope)))
        v = self.value(e, scope) if e.kind == 'lend' else self.looked(e, scope); inner = at(v)
        if isinstance(inner, bytes): return map(Byte, inner)
        if isinstance(inner, list): return [self.item_cell(v, i) for i in range(len(inner))] if isinstance(v, Cell) and e.kind == 'lend' else list(inner)
        if not isinstance(v, Cell): box = [v]; v = Cell(lambda: box[0], lambda x: box.__setitem__(0, x))
        return self.walker(v)
    def walker(self, c):
        while (got := self.method(c, 'next!', [])).name == 'Some': yield got.values[0]
