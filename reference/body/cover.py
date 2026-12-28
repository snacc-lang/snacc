"""Which values a list of patterns covers."""
from kinds import *


class Cover:
    # Which values a list of patterns covers.
    def row(self, p):
        k = p.kind
        if k in ('any', 'bind'): return None
        if k == 'literal': return ('=', p.value), []
        if k == 'ways': return ('|', None), [self.row(w) for w in p.ways]
        n = len(p.items or []); subs = [None] * n
        for i, (_, x) in zip(p.parts.get('order', range(n)), p.items or []): subs[i] = self.row(x)
        return ((p.real if k == 'shape' else '()'), None), subs
    def shapes(self, t):
        t = bare(t)
        if isinstance(t, Group): return {'()': t.types}
        if isinstance(t, Named) and t.decl.shape in ('record', 'either') and t.decl.home:
            by = {n: a for (n, _), a in zip(t.decl.of, t.args)}
            return {n: [replace(x, by) for x in k[1]] if k else [] for n, k in t.decl.kinds.items()}
    def missing(self, rows, types):
        """An example no row covers, or None."""
        if not types: return None if rows else []
        flat = [r for row in rows for r in ([[w] + row[1:] for w in self.flat(row[0])] if row[0] else [row])]
        shapes = self.shapes(types[0]); used = {r[0][0] for r in flat if r[0]}
        # A type is opened up only when the patterns name all its shapes, or a type that holds itself would never end.
        if shapes is not None and {u[0] for u in used} >= set(shapes):
            for name, inner in shapes.items():
                sub = [(r[0][1] if r[0] else [None] * len(inner)) + r[1:] for r in flat if not r[0] or r[0][0][0] == name]
                got = self.missing(sub, [*inner, *types[1:]])
                if got is not None: mine, rest = got[:len(inner)], got[len(inner):]; return [('' if name == '()' else name) + (f'({", ".join(mine)})' if mine else '')] + rest
            return None
        got = self.missing([r[1:] for r in flat if not r[0]], types[1:])
        name = next((n + ('(...)' if inner else '') for n, inner in (shapes or {}).items() if used and n not in {u[0] for u in used}), '_')
        return [name] + got if got is not None else None
    def flat(self, r): return [x for w in r[1] for x in (self.flat(w) if w else [None])] if r and r[0][0] == '|' else [r]
    def covers(self, rows, new, t):
        """Whether the rows already cover everything the new pattern fits."""
        def useful(rows, q, types):
            if not q: return not rows
            if q[0] and q[0][0][0] == '|': return any(useful(rows, [w] + q[1:], types) for w in self.flat(q[0]))
            flat = [r for row in rows for r in ([[w] + row[1:] for w in self.flat(row[0])] if row[0] else [row])]
            shapes = self.shapes(types[0])
            def into(name, inner, subs): return useful([(r[0][1] if r[0] else [None] * len(inner)) + r[1:] for r in flat if not r[0] or r[0][0][0] == name], subs + q[1:], [*inner, *types[1:]])
            if shapes is not None:
                if q[0]: return into(q[0][0][0], shapes[q[0][0][0]], q[0][1])
                if {r[0][0][0] for r in flat if r[0]} >= set(shapes): return any(into(n, inner, [None] * len(inner)) for n, inner in shapes.items())
            if q[0]: return useful([r[1:] for r in flat if not r[0] or r[0][0] == q[0][0]], q[1:], types[1:])
            return useful([r[1:] for r in flat if not r[0]], q[1:], types[1:])
        return not useful([[r] for r in rows], [self.row(new)], [t])
