"""The cells that a name, a part or an item stands in."""
from .built import item
from .values import *


class Places:
    # Places.
    def place(self, e, scope):
        if e.kind == 'name':
            s = scope.find(e.name)
            if not s: v = self.value(e, scope); return Cell(lambda: v, None)
            v = s.names[e.name]
            return v if isinstance(v, Cell) else Cell(lambda: s.names[e.name], lambda x: s.names.__setitem__(e.name, x))
        if e.kind not in ('part', 'index') or e.kind == 'part' and self.module(e.of, scope): v = self.value(e, scope); return v if isinstance(v, Cell) else Cell(lambda: v, None)
        outer = self.place(e.of, scope)
        c = self.item_cell(outer, at(self.value(e.which, scope))) if e.kind == 'index' else self.part_cell(outer, e.name)
        v = c.get(); return v if isinstance(v, Cell) else c
    def item_cell(self, outer, i): item(at(outer), i); return Cell(lambda: at(outer)[i], lambda x: at(outer).__setitem__(i, x))
    def part_cell(self, outer, name):
        def put(x): g = at(outer); i = g.names.index(name); vs = [*g.values[:i], x, *g.values[i + 1:]]; outer.set(Kind(g.name, g.decl, vs, g.names) if isinstance(g, Kind) else Group(g.names, vs))
        return Cell(lambda: self.part(at(outer), name), put)
    def part(self, v, name): return v.values[v.names.index(name)]
