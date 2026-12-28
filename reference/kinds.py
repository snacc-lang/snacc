"""The types the checker reasons about, and what can be asked of one."""
from dataclasses import dataclass, field


# Types.
@dataclass(eq=False)
class Decl:
    """A named type, or an interface."""
    name: str
    of: list                                    # (parameter, bound interface or None)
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
class Rigid: name: str; bound: object = None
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

def is_(d): return Named(d)

INT, BYTE, TEXT = (Decl(n, []) for n in ('Int', 'Byte', 'Text'))
LIST, SHARED = Decl('List', [('T', None)]), Decl('Shared', [('T', None)])
OUTPUT, INPUT, SYSTEM = Decl('Output', []), Decl('Input', []), Decl('System', [], shape='record')
Int, Byte, Text, UNIT, NEVER = is_(INT), is_(BYTE), is_(TEXT), Group((), ()), Never()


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
def show(t):
    t = plain(t); many = lambda ts: '(' + ', '.join(map(show, ts)) + ')'
    if isinstance(t, (Named, Any)): return ('any ' if isinstance(t, Any) else '') + t.decl.name + (many(t.args) if t.args else '')
    if isinstance(t, Group): return '(' + ', '.join((n + ': ' if n else '') + show(x) for n, x in zip(t.names or [''] * len(t.types), t.types)) + ')'
    if isinstance(t, Fun): return many(t.params) + ' -> ' + show(t.gives)
    if isinstance(t, Ref): return ('&var ' if t.var else '&') + show(t.of)
    return t.name if isinstance(t, Rigid) else {Never: 'nothing', Mod: 'a module', Var: 'a type not known yet'}[type(t)]
def inside(d, args):
    """The types a value of this named type holds."""
    by = {n: a for (n, _), a in zip(d.of, args)}
    return [replace(x, by) for k in d.kinds.values() if k for x in k[1]]
def holds(t, test, seen=(), stop=lambda x: False):
    """Whether some type inside t passes the test."""
    t = plain(t)
    if stop(t): return False
    if test(t): return True
    if isinstance(t, Named):
        if t.decl in seen: return False
        return any(holds(x, test, seen + (t.decl,), stop) for x in (*t.args, *inside(t.decl, t.args)))
    return isinstance(t, Group) and any(holds(x, test, seen, stop) for x in t.types)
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
# A `&var` itself is lent on. A value that has one inside has one owner, or there would be two of it.
def moves(t): return not isinstance(plain(t), Ref) and holds(t, lambda x: isinstance(x, (Any, Rigid, Var)) or isinstance(x, Ref) and x.var or isinstance(x, Named) and (x.decl in (LIST, SHARED) or recursive(x.decl)))
def shared(t): return isinstance(plain(t), Named) and plain(t).decl is SHARED
def changing(t): return holds(t, lambda x: isinstance(x, Ref) and x.var)
def single(t):
    """Whether there can only be one of it: a `&var` is inside, or may be for all that is known. Behind a `Shared` a `&var` only reads."""
    return holds(t, lambda x: isinstance(x, Ref) and x.var or isinstance(x, Rigid) and not (x.bound and 'copy' in x.bound.members), stop=lambda x: isinstance(x, Named) and x.decl is SHARED)
def why_single(t): return 'its bound has no copy' if isinstance(t, Rigid) else 'there is a &var inside, and that has one owner'
def points(a, b):
    """Whether something of type a can hold a reference to something that a value of type b owns, or that only it can change."""
    ends, unknown = [], lambda x: isinstance(x, (Fun, Var))
    def collect(t, path):
        t = plain(t)
        if unknown(t) or len(path) > 40: return True
        if isinstance(t, Ref): ends.append(t.of); return collect(t.of, path)
        if isinstance(t, Group): return any(collect(x, path) for x in t.types)
        return isinstance(t, Named) and t not in path and any(collect(x, path + (t,)) for x in (*t.args, *inside(t.decl, t.args)))
    def owns(t, path):
        t = plain(t)
        if unknown(t) or isinstance(t, (Any, Rigid)) or len(path) > 40 or any(alike(t, x) for x in ends): return True
        if isinstance(t, Ref): return t.var and owns(t.of, path)    # only it can change what a `&var` leads to
        if isinstance(t, Group): return any(owns(x, path) for x in t.types)
        return isinstance(t, Named) and t not in path and any(owns(x, path + (t,)) for x in (*t.args, *inside(t.decl, t.args)))
    return collect(a, ()) or bool(ends) and owns(b, ())
def alike(a, b):
    """Whether two types may turn out to be the same."""
    a, b = plain(a), plain(b)
    if isinstance(a, Var) or isinstance(b, Var): return True
    if type(a) is not type(b): return False
    if isinstance(a, (Named, Any)): return a.decl is b.decl and all(map(alike, a.args, b.args))
    if isinstance(a, Group): return len(a.types) == len(b.types) and all(map(alike, a.types, b.types))
    if isinstance(a, Fun): return len(a.params) == len(b.params) and all(map(alike, a.params, b.params)) and alike(a.gives, b.gives)
    return a.var == b.var and alike(a.of, b.of) if isinstance(a, Ref) else a == b
def has(t, part):
    """Whether a type is the other one, or has it inside as far as it is written."""
    t = plain(t)
    return alike(t, part) or any(has(x, part) for x in (t.args if isinstance(t, (Named, Any)) else t.types if isinstance(t, Group) else (t.of,) if isinstance(t, Ref) else ()))
def keeps(t):
    """Whether it may hold a reference. An `any` never does."""
    return holds(t, lambda x: isinstance(x, (Ref, Fun, Rigid, Var)))
def refers(t):
    """Whether it certainly is a type that holds references. A function holds what it captured."""
    return holds(t, lambda x: isinstance(x, (Ref, Fun)))
def lends(t, path=()):
    """What each `&var` inside a type leads to. Behind a `&` one only reads."""
    t = plain(t)
    if isinstance(t, Ref): return [t.of, *lends(t.of, path)] if t.var else []
    if isinstance(t, Group): return [y for x in t.types for y in lends(x, path)]
    if not isinstance(t, Named) or t in path or len(path) > 40: return []
    return [y for x in (*t.args, *inside(t.decl, t.args)) for y in lends(x, path + (t,))]
def opaque(t): return holds(t, lambda x: isinstance(x, (Rigid, Var)))
def makes(t):
    """Whether there is a function in it, or behind its bound, that can make a T out of something else."""
    return holds(t, lambda x: isinstance(x, Fun) or isinstance(x, Rigid) and x.bound and any(n != 'copy' and opaque(m.type.gives) for n, m in x.bound.members.items()))
