"""Whether a value fits a pattern, and what the pattern names in it."""
from .values import *


class Fitting:
    def fits(self, p, v, found):
        k = p.kind
        if k == 'any': return True
        if k == 'bind': found[p.name] = v; return True
        if k == 'ways':
            for w in p.ways:
                mine = {}
                if self.fits(w, v, mine): found.update(mine); return True
            return False
        inner = at(v)
        if k == 'literal': return inner == p.value
        if k == 'shape':
            if isinstance(inner, bool): return p.real == str(inner)
            if inner.name != p.real: return False
        for i, (_, x) in zip(p.parts.get('order', ()), p.items or ()):
            if not self.fits(x, self.inner_cell(v, i) if isinstance(v, Cell) and self.lent(v) else inner.values[i], found): return False
        return True
    def lent(self, v): return getattr(v, 'set', None) is not None
    def inner_cell(self, outer, i):
        def put(x): g = at(outer); vs = [*g.values[:i], x, *g.values[i + 1:]]; outer.set(Kind(g.name, g.decl, vs, g.names) if isinstance(g, Kind) else Group(g.names, vs))
        return Cell(lambda: at(outer).values[i], put)
