"""Refuses type parameters that are passed on as ever larger types, which have no last copy: docs/spec/types.md."""
from kinds import *
from parse.tree import Refused


def mentions(t, name):
    t = plain(t)
    if isinstance(t, Rigid): return t.name == name
    if isinstance(t, (Named, Any)): return any(mentions(x, name) for x in t.args)
    if isinstance(t, Group): return any(mentions(x, name) for x in t.types)
    if isinstance(t, Fun): return any(mentions(x, name) for x in (*t.params, t.gives))
    return isinstance(t, Ref) and mentions(t.of, name)


class Graph:
    """Arrows between type parameters. A parameter is its definition's node and its name."""
    def __init__(self): self.arrows, self.growing = {}, []

    def passes(self, source, names, target, by, file, at):
        for param, given in by.items():
            given = plain(given)
            for name in names:
                if not mentions(given, name): continue
                start, end = (id(source[0]), name), (id(target[0]), param)
                self.arrows.setdefault(start, set()).add(end)
                if not (isinstance(given, Rigid) and given.name == name):
                    self.growing.append((start, end, f'{source[1]} passes {show(given)} as {param} of {target[1]}, which leads back to its own {name}, so the types grow without end', file, at))

    def body(self, file, node, decl, of, used):
        """What a function passes on: `used` is what its body uses with type arguments."""
        called = lambda n, d: (n, f'{d.name}.{n.name}' if d else n.name)
        for _, target, owner, by, at in used: self.passes(called(node, decl), of, called(target, owner), by, file, at.at)

    def declared(self, file, decls):
        """What a value of each type holds. A function type and an `any` hold nothing of what they name."""
        for d in decls:
            names = [n for n, _ in d.of]
            def held(t):
                t = plain(t)
                if isinstance(t, Named):
                    if t.decl.node: self.passes((d.node, d.name), names, (t.decl.node, t.decl.name), {n: a for (n, _), a in zip(t.decl.of, t.args)}, file, d.node.at)
                    for x in t.args: held(x)
                elif isinstance(t, Group):
                    for x in t.types: held(x)
                elif isinstance(t, Ref): held(t.of)
            for k in d.kinds.values():
                for t in k[1] if k else (): held(t)

    def leads(self, start, goal):
        seen, todo = set(), [start]
        while todo:
            at = todo.pop()
            if at == goal: return True
            if at not in seen: seen.add(at); todo += self.arrows.get(at, ())
        return False

    def refuse(self):
        for start, end, why, file, at in self.growing:
            if self.leads(end, start):
                e = Refused('type.growing', why, at); e.file = file
                raise e
