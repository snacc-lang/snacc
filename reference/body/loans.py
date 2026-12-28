"""Which names keep which values lent, and what that forbids."""
from dataclasses import dataclass, field
from kinds import *


# Names and what they lend.
@dataclass(eq=False)
class Local:
    name: str
    type: object
    var: bool
    depth: int
    lent: list = field(default_factory=list)    # loans this name keeps alive
    params: tuple = None    # the parameter names, when it is a function written here
@dataclass(frozen=True)
class Loan:
    root: object
    path: tuple
    var: bool
    through: bool = False
    type: object = field(default=None, compare=False)   # of what is lent; None when whoever got it can point there, whatever its type


class Lending:
    # Lending.
    def access(self, p, how, at, but=None):
        """how: read, change, move, & or &var."""
        if p.root is None: return
        if p.root in self.moved: self.refuse('move.used', f'{p.root.name} has moved away', at)
        for s in self.scopes:
            for l in s.values():
                if l is but: continue
                for x in l.lent: self.clash(x, p.root, p.path, how, at)
    def clash(self, x, root, path, how, at):
        if x.root is root and all(a == b for a, b in zip(x.path, path)) and (x.var or how not in ('read', '&')):
            self.refuse('loan.busy', f'{root.name or "this value"} is lent and cannot be used like this', at)
    def given(self, type, lent):
        """The loans that something of this type can hold, out of those a function was given."""
        return [l for l in lent if l.type is None or points(type, l.type)] if keeps(type) else []
    def leaves(self, lent, depth, at):
        """A value with these loans goes to a place that lives as long as scope `depth - 1`."""
        for x in lent:
            if not x.through and x.root.depth >= depth: self.refuse('loan.outlives', f'this points at {x.root.name or "a value"} that is gone by then', at)
    def lend(self, p, var, at):
        self.access(p, '&var' if var else '&', at)
        if var and not p.can: self.refuse('change.fixed', f'{p.root.name if p.root else "this"} cannot be changed', at)
        return self.lent_out(p, var)
    def lent_on(self, p, at):
        """The `&var` inside a value that stays where it is: whoever gets it has it alone."""
        self.access(p, '&var', at); return self.lent_out(p, True)
    def lent_out(self, p, var):
        # Behind a `&` nothing can be changed, also not through a `&var` that is found there.
        more = list(p.lent) if var else self.quiet(p.lent)
        return more if p.through == '&' else [Loan(p.root or Local('', p.type, False, 1 << 30, list(p.lent)), p.path, var, p.through == '&var', p.type), *more]
    def quiet(self, lent): return [Loan(x.root, x.path, False, x.through, x.type) for x in lent]

    def hold(self, e):
        """What an expression has already looked at stays lent until all of it is worked out."""
        if not self.is_place(e): return
        p = self.placed.get(id(e)) or self.follow(self.place(e))
        if p.root and plain(p.type) not in (Int, Byte): self.hidden([Loan(p.root, p.path, False, True)])

    def says_which(self, e):
        """Whether this only says which name is meant, `x`, `&x` or `&var x`. That name stays where it is, whatever it holds.
        A reference that a function gave may point at an item, and what is in a `Shared` goes away with it."""
        e = e.of if e.kind == 'lend' else e; l = self.find(e.name) if e.kind == 'name' else None
        if not l: return False
        t = bare(l.type); return not (isinstance(t, Named) and t.decl is SHARED)
    def waits(self, before, lent, at):
        """A value of several, like an argument, waits for the ones after it, and nothing uses its references yet."""
        for old in before:
            for new in lent: self.clash(old, new.root, new.path, '&var' if new.var else '&', at)
        for x in before:
            if x.root in self.moved: self.refuse('move.used', f'{x.root.name} has moved away', at)
        if not self.says_which(at): self.hidden(self.quiet(lent))
        return before + lent

    def owned(self, t, lent, at):
        """Asked of everything that goes where no name of this function holds it: behind a `&var`, or into an `any`."""
        if refers(t) or opaque(t) and lent: self.refuse('loan.behind', f'this {show(t)} holds a reference, and only a name can keep one', at)
    def called(self, params, gives, made, lent, at, value=False):
        """What every call does with loans, however it is written. `made` are the types its type parameters stand for, None when the function is not known. `value`: it is one that captured things."""
        into = [(None if n or not isinstance(plain(p), Ref) else i, x) for i, p in enumerate(params) for n, x in enumerate(lends(p))]
        for i, x in into:
            # Written out, no function puts a reference there. One with type parameters does not know that it would.
            tells = refers(x) if made is None else any(refers(v) and has(x, v) for v in made)
            # A `&var` inside a value may get what stands beside it there.
            if tells and (i is None or any(keeps(p) for k, p in enumerate(params) if k != i)): self.refuse('loan.behind', f'this could put a reference into the {show(x)} behind the &var', at)
            if opaque(x): self.owned(x, self.given(x, lent), at)
        if any(map(refers, made or ())) and any(holds(x, lambda y: isinstance(y, Any)) for x in (gives, *(x for _, x in into))): self.refuse('loan.behind', 'this could put a reference into an any', at)
        if opaque(gives) and (value or any(map(makes, params))): return [Loan(l.root, l.path, l.var, l.through) for l in lent]
        return self.given(gives, lent)

    def inside(self, p, lent):
        """What a value can hold that is taken out from behind a reference: whatever the names hold that the reference leads to, but not the reference."""
        return [y for x in lent for y in x.root.lent] if p.through else list(lent)
    def keep_in(self, root, lent, at):
        self.leaves(lent, root.depth + 1, at)
        root.lent = root.lent + [l for n, l in enumerate(lent) if l.root.depth < 1 << 30 and l not in root.lent and l not in lent[:n]]
    def held(self, depth):
        """How many loans the names around here hold, up to this depth of scopes."""
        return sum(len(l.lent) for s in self.scopes[:depth] for l in s.values())
