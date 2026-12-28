"""Checks one function body, or one value of a file. Each concern of Body is a file beside this one."""
from kinds import *
from parse.tree import Refused
from .agreement import Agreement
from .blocks import Blocks
from .calls import Calls
from .cover import Cover
from .loans import Lending, Local
from .operators import Operators
from .patterns import Patterns
from .places import Places
from .values import Values


class Body(Agreement, Lending, Places, Values, Operators, Calls, Patterns, Cover, Blocks):
    """Checks one function body, or one value of a file."""
    def __init__(self, file, of, me=None): self.file, self.of, self.me = file, of, me; self.scopes, self.moved, self.loops, self.gives, self.asked, self.floor = [], {}, [], None, [], 0; self.used, self.inner, self.stores = [], [], []; self.granted = set()

    def refuse(self, code, text, at): raise Refused(code, text, at if isinstance(at, tuple) else at.at)
    def bool(self): return Named(self.file.core.kind('Bool'))

    def whole(self, e, want):
        self.push(); t, lent = self.use(e, want); self.finish()
        return self.settled(t, e.at)
    def settled(self, t, at):
        if holds(t, lambda x: isinstance(x, Var)): self.refuse('type.unclear', 'say what type this is', at)
        return t
    def finish(self):
        self.settle(last=True)
        for t, at in self.asked: self.settled(t, at)
        for t, at in self.stores:
            if refers(t): self.owned(t, at)
        for *_, by, at in self.used:
            for n, t in by.items():
                if holds(t, lambda x: isinstance(x, Var)): self.refuse('type.unclear', f'nothing says what {n} is here', at)
        for t, at in self.inner:
            if isinstance(plain(t), Ref) and plain(t).var: self.refuse('loan.inside', 'a &var stands alone: it cannot be a part, an item or a T', at)
        for home, node, decl, by, at in self.used: self.file.again(home, node, decl, frozenset(n for n, t in by.items() if refers(t)), at.at)

    def function(self, f, t, at):
        self.gives = t.gives; self.push()
        for p, x in zip(f.params, t.params): self.name(p.name, x, p.at)
        got, lent = self.block(f.body, t.gives, scope=False)
        self.leaves(lent, len(self.scopes), f.body.lines[-1] if f.body.lines else at); self.pop()
        if self.floor == 0: self.finish()

    # Scopes and names.
    def push(self): self.scopes.append({})
    def pop(self):
        for l in self.scopes.pop().values(): self.moved.pop(l, None)
    def find(self, name):
        for s in reversed(self.scopes):
            if name in s: return s[name]
    def name(self, name, type, at, var=False, lent=()):
        if name == '_': return
        if name.endswith('!'): self.refuse('name.mark', 'only functions of files and types end in !', at)
        f = self.file
        if self.find(name) or name in f.values or name in f.uses or name == 'bits' or name in PROVIDED: self.refuse('name.twice', f'{name} is already visible here', at)
        l = self.scopes[-1][name] = Local(name, type, var, len(self.scopes), list(lent)); self.asked.append((type, at)); return l
    def hidden(self, lent): self.scopes[-1][object()] = Local('', UNIT, False, len(self.scopes), list(lent))
