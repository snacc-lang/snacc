"""The types the checker reasons about, and what can be asked of one."""
from dataclasses import dataclass, field


# Types.
@dataclass(eq=False)
class Decl:
    """A named type, or an interface."""
    name: str
    of: list                                    # (parameter, the interfaces it is bound to)
    home: object = None
    node: object = None
    shape: str = 'plain'                        # plain, record, either, interface
    kinds: dict = field(default_factory=dict)   # alternative: (names, types) or None
    members: dict = field(default_factory=dict) # name: Member
    ready: bool = True

@dataclass(frozen=True)
class Named: decl: object; args: tuple = ()
@dataclass(frozen=True)
class Group: names: tuple; types: tuple
@dataclass(frozen=True)
class Fun: params: tuple; gives: object
@dataclass(frozen=True)
class Ref: var: bool; of: object
@dataclass(frozen=True)
class Any: decl: object; args: tuple = ()
@dataclass(frozen=True)
class Rigid: name: str; bounds: tuple = (); holds: bool = False    # whether it is known to hold references
@dataclass(frozen=True)
class Never: pass
@dataclass(frozen=True)
class Mod: file: object
class Var:
    link = None
@dataclass
class Member:
    how: object             # '', '&', '&var' or None for a function of the type itself
    names: tuple
    type: Fun               # without self
    of: tuple = ()          # its own type parameters
    node: object = None     # where it is written
    block: object = None    # the Decl or the Block it stands in
    whole: object = None    # its type as it is written, when `type` has what the block is for filled in

@dataclass(eq=False)
class Block:
    """Functions that `home` gives to a type defined before."""
    decl: object
    node: object
    of: list
    me: object              # the type it is for
    home: object
    @property
    def name(self): return self.decl.name
def whole(block, of):
    """What `self` is in the functions of this type or block."""
    return replace(block.me, of) if isinstance(block, Block) else Named(block, tuple(of[n] for n, _ in block.of))

def is_(d): return Named(d)

INT, BYTE, TEXT = (Decl(n, []) for n in ('Int', 'Byte', 'Text'))
LIST, SHARED = Decl('List', [('T', None)]), Decl('Shared', [('T', None)])
OUTPUT, INPUT, FILES, SYSTEM = Decl('Output', []), Decl('Input', []), Decl('Files', []), Decl('System', [], shape='record')
Int, Byte, Text, UNIT, NEVER = is_(INT), is_(BYTE), is_(TEXT), Group((), ()), Never()
NOWHERE = Decl('Never', [])
# What core defines besides types.
def _replace(): t = Var(); return Fun((Ref(True, t), t), t)
PROVIDED = {'exit': (('code',), lambda: Fun((Int,), NEVER)), 'stop': (('message',), lambda: Fun((Text,), NEVER)), 'replace!': (('place', 'new'), _replace)}


def plain(t):
    while isinstance(t, Var) and t.link: t = t.link
    return t
def bare(t):
    """What a reference points at."""
    t = plain(t)
    while isinstance(t, Ref): t = plain(t.of)
    return t
def replace(t, by):
    t = plain(t); go = lambda x: replace(x, by)
    if isinstance(t, Rigid): return by.get(t.name, t)
    if isinstance(t, (Named, Any)): return type(t)(t.decl, tuple(map(go, t.args)))
    if isinstance(t, Group): return Group(t.names, tuple(map(go, t.types)))
    if isinstance(t, Fun): return Fun(tuple(map(go, t.params)), go(t.gives))
    if isinstance(t, Ref): return Ref(t.var, go(t.of))
    return t
def unref(t):
    """The type with every reference in it read."""
    t = bare(t)
    if isinstance(t, (Named, Any)): return type(t)(t.decl, tuple(map(unref, t.args)))
    return Group(t.names, tuple(map(unref, t.types))) if isinstance(t, Group) else t
def settled(t):
    """The type with nothing in it that is only linked to another."""
    return replace(t, {None: None})
def show(t):
    t = plain(t); many = lambda ts: '(' + ', '.join(map(show, ts)) + ')'
    if isinstance(t, (Named, Any)): return ('any ' if isinstance(t, Any) else '') + t.decl.name + (many(t.args) if t.args else '')
    if isinstance(t, Group): return '(' + ', '.join((n + ': ' if n else '') + show(x) for n, x in zip(t.names or [''] * len(t.types), t.types)) + ')'
    if isinstance(t, Fun): return many(t.params) + ' -> ' + show(t.gives)
    if isinstance(t, Ref): return ('&var ' if t.var else '&') + show(t.of)
    return t.name if isinstance(t, Rigid) else {Never: 'Never', Mod: 'a module', Var: 'a type not known yet'}[type(t)]
def inside(d, args):
    """The types a value of this named type holds."""
    by = {n: a for (n, _), a in zip(d.of, args)}
    return [replace(x, by) for k in d.kinds.values() if k for x in k[1]]
def holds(t, test, seen=None):
    """Whether some type inside t passes the test. No type holds ever larger ones, so there are only so many to look into."""
    t = plain(t); seen = set() if seen is None else seen
    if test(t): return True
    if isinstance(t, Named):
        if t in seen: return False
        seen.add(t)
        return any(holds(x, test, seen) for x in (*t.args, *inside(t.decl, t.args)))
    return isinstance(t, Group) and any(holds(x, test, seen) for x in t.types)
def recursive(d):
    seen, todo = set(), [x for k in d.kinds.values() if k for x in k[1]]
    while todo:
        t = plain(todo.pop())
        if isinstance(t, Named):
            if t.decl is d: return True
            todo += t.args
            if t.decl not in seen: seen.add(t.decl); todo += [x for k in t.decl.kinds.values() if k for x in k[1]]
        elif isinstance(t, Group): todo += t.types
    return False
def moves(t): return not isinstance(plain(t), Ref) and holds(t, lambda x: isinstance(x, (Any, Rigid, Var)) or isinstance(x, Named) and (x.decl in (LIST, SHARED) or recursive(x.decl)))
def points(a, b):
    """Whether something of type a can hold a reference to something that a value of type b owns, or that only it can change."""
    ends, unknown = [], lambda x: isinstance(x, (Fun, Var))
    def first(t, seen):
        if t in seen: return False
        seen.add(t); return True
    def collect(t, seen):
        t = plain(t)
        if unknown(t): return True
        if isinstance(t, Ref): ends.append(t.of); return collect(t.of, seen)
        if isinstance(t, Group): return any(collect(x, seen) for x in t.types)
        return isinstance(t, Named) and first(t, seen) and any(collect(x, seen) for x in (*t.args, *inside(t.decl, t.args)))
    def owns(t, seen):
        t = plain(t)
        if unknown(t) or isinstance(t, (Any, Rigid)) or any(alike(t, x) for x in ends): return True
        if isinstance(t, Ref): return t.var and owns(t.of, seen)    # only it can change what a `&var` leads to
        if isinstance(t, Group): return any(owns(x, seen) for x in t.types)
        return isinstance(t, Named) and first(t, seen) and any(owns(x, seen) for x in (*t.args, *inside(t.decl, t.args)))
    return collect(a, set()) or bool(ends) and owns(b, set())
def alike(a, b):
    """Whether two types may turn out to be the same."""
    a, b = plain(a), plain(b)
    if isinstance(a, Var) or isinstance(b, Var): return True
    if type(a) is not type(b): return False
    if isinstance(a, (Named, Any)): return a.decl is b.decl and all(map(alike, a.args, b.args))
    if isinstance(a, Group): return (a.names == b.names or not a.names or not b.names) and len(a.types) == len(b.types) and all(map(alike, a.types, b.types))
    if isinstance(a, Fun): return len(a.params) == len(b.params) and all(map(alike, a.params, b.params)) and alike(a.gives, b.gives)
    return a.var == b.var and alike(a.of, b.of) if isinstance(a, Ref) else a == b
def keeps(t):
    """Whether it may hold a reference. An `any` never does, and a type parameter only where it is known to."""
    return holds(t, lambda x: isinstance(x, (Ref, Fun, Var)) or isinstance(x, Rigid) and x.holds)
def refers(t):
    """Whether it certainly is a type that holds references. A function holds what it captured."""
    return holds(t, lambda x: isinstance(x, (Ref, Fun)) or isinstance(x, Rigid) and x.holds)
def unequal(t):
    """Whether `==` cannot compare it. A type parameter has to say that it can."""
    return holds(t, lambda x: isinstance(x, (Fun, Any)) or isinstance(x, Rigid) and not any(b.decl.name == 'Equal' and b.decl.home.name == 'core' for b in x.bounds) or x in (Named(OUTPUT), Named(INPUT), Named(FILES)))
def leads(t):
    """Whether it holds a type parameter that holds references, or a reference to any type parameter: code that is not known here may point that at everything."""
    seen = set()
    def named(x): return isinstance(x, Rigid) or isinstance(x, Ref) and holds(x.of, named, seen)
    return holds(t, lambda x: isinstance(x, Rigid) and x.holds or isinstance(x, Ref) and named(x))
def makes(t):
    """Whether something in it, or behind it, runs code that is not known here. Only that can make a T: all other code passes on one that it was given."""
    seen = set()
    def here(x): return isinstance(x, (Fun, Any)) or isinstance(x, Rigid) and bool(x.bounds) or isinstance(x, Ref) and holds(x.of, here, seen)
    return holds(t, here, seen)
