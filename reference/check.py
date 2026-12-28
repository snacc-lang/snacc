"""Decides whether a program is snacc: names, types, complete choices, moves and references, as docs/spec says."""
from contextlib import contextmanager
from dataclasses import dataclass, field
import syntax
from syntax import Node, Refused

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
PRELUDE = '''
Bool = True | False
Option(T) = Some(T) | None
Result(T, E) = Ok(T) | Err(E)
Ordered = interface { less: (&self, &Self) -> Bool }
Show = interface { text: (&self) -> Text }
'''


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
def holds(t, test, seen=()):
    """Whether some type inside t passes the test."""
    t = plain(t)
    if test(t): return True
    if isinstance(t, Named):
        if t.decl in seen: return False
        return any(holds(x, test, seen + (t.decl,)) for x in (*t.args, *inside(t.decl, t.args)))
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
# A `&var` itself is lent on. A value that has one inside has one owner, or there would be two of it.
def moves(t): return not isinstance(plain(t), Ref) and holds(t, lambda x: isinstance(x, (Any, Rigid, Var)) or isinstance(x, Ref) and x.var or isinstance(x, Named) and (x.decl in (LIST, SHARED) or recursive(x.decl)))
def changing(t): return holds(t, lambda x: isinstance(x, Ref) and x.var)
def keeps(t): return holds(t, lambda x: isinstance(x, (Ref, Fun, Var)))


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
class Loan: root: object; path: tuple; var: bool; through: bool = False
@dataclass
class Place:
    type: object
    root: object
    path: tuple = ()
    can: bool = False       # may be changed
    through: str = ''       # '', '&' or '&var': the last kind of reference followed
    lent: list = field(default_factory=list)
    fixed: bool = False     # inside a `Shared`, where even a `&var` only reads
    @property
    def reads(self): return self.through == '&' or self.fixed


class File:
    def __init__(self, name, tree, load, core):
        self.name, self.tree, self.core = name, tree, core
        self.kinds, self.alternatives, self.values, self.types, self.busy, self.uses, self.owners = {}, {}, {}, {}, set(), {}, {}
        for n in tree.items:
            if n.kind == 'use': self.once(n.path[-1], n.at); self.uses[n.path[-1]] = load(n.path, n.at)
            elif n.kind == 'named': self.once(n.name, n.at); self.values[n.name] = n
            elif n.kind in ('kind_of', 'interface'):
                self.once(n.name, n.at); self.kinds[n.name] = Decl(n.name, [], self, n, ready=False)
                if n.kind == 'kind_of' and n.type.kind == 'either':
                    for k in n.type.kinds: self.once(k.path[0], k.at); self.alternatives[k.path[0]] = self.kinds[n.name]

    def once(self, name, at):
        if name in self.uses or name in self.values or name in self.kinds or name in self.alternatives or self.core and (self.core.kind(name) or self.core.owner(name) or name in ('stop', 'bits')):
            raise Refused('name.twice', f'{name} is already defined', at)

    BUILT = {d.name: d for d in (INT, BYTE, TEXT, LIST, SHARED, SYSTEM)}
    def kind(self, name): return self.kinds.get(name) or (self.core.kind(name) if self.core else self.BUILT.get(name))
    def owner(self, name):
        d = self.alternatives.get(name) or (self.core.owner(name) if self.core else None)
        if d: self.fill(d); return d
        d = self.kind(name)
        if d: self.fill(d); d = d.members['='].decl if d.shape == 'alias' else d
        if d and d.home: d.home.fill(d)
        return d if d and d.shape == 'record' else None

    # Reading types.
    def type(self, n, of=None, self_type=None, bare=False):
        """`bare` also takes an interface, and a type whose parameters are left open: what a second name and `any` need."""
        go = lambda x: self.type(x, of, self_type); k = n.kind; of = of or {}
        if k == 'ref': 
            t = go(n.of)
            return Ref(n.var, t)
        if k == 'group_type':
            names = tuple(x or '' for x, _ in n.items)
            if any(names) and not all(names): raise Refused('group.order', 'name all parts of a group or none', n.at)
            if len(set(names)) != len(names) and any(names): raise Refused('group.twice', 'a name is given twice', n.at)
            return Group(names if any(names) else (), tuple(go(x) for _, x in n.items))
        if k == 'arrow': return Fun(tuple(map(go, n.params)), go(n.gives))
        if k == 'any_type':
            t = self.type(n.of, of, self_type, bare=True)
            if not isinstance(t, Named) or t.decl.shape != 'interface': raise Refused('type.mismatch', 'any needs an interface', n.at)
            return Any(t.decl, t.args)
        if k != 'named_type': raise Refused('grammar.type', 'this cannot stand here', n.at)
        name, home = n.path[-1], self
        for step in n.path[:-1]:
            if step not in home.uses: raise Refused('name.unknown', f'{step} is not a module here', n.at)
            home = home.uses[step]
        if home is not self and name.startswith('_'): raise Refused('name.private', f'{name} is private to its file', n.at)
        if home is self and not n.items:
            if name in of: return of[name]
            if name == 'Self' and self_type: return self_type
        d = home.kinds.get(name) if home is not self else self.kind(name)
        if not d: raise Refused('name.unknown', f'{name} is not a type here', n.at)
        args = tuple(go(x) for _, x in n.items or [])
        self.fill(d, shallow=True)
        count = len(d.of)
        if len(args) != count and not (bare and not args and n.items is None): raise Refused('type.count', f'{name} needs {count} type parameters', n.at)
        if d.shape == 'alias': d, args = d.members['='].decl, args or d.members['='].args
        if d.shape == 'interface' and not bare: raise Refused('type.mismatch', f'{name} is an interface; write any {name}', n.at)
        return Named(d, args)

    def bounds(self, of, at):
        out = {}
        for name, bound in of:
            if name in out or self.kind(name) or self.owner(name): raise Refused('name.twice', f'{name} is already defined', at)
            d = bound and self.kind(bound)
            if bound and (not d or d.node is None or d.node.kind != 'interface'): raise Refused('name.unknown', f'{bound} is not an interface here', at)
            out[name] = Rigid(name, d)
        return out

    def fill(self, d, shallow=False):
        """Work out what a named type holds and does, once."""
        if d.ready or d.home is not self and d.home.fill(d, shallow) is None: return
        n = d.node
        if d.shape == 'plain':
            d.of = [(x, None) for x, _ in n.of]
            t = n.type if n.kind == 'kind_of' else None
            d.shape = 'interface' if t is None else {'either': 'either', 'group_type': 'record'}.get(t.kind, 'alias')
            if d.shape == 'alias':
                if n.members or n.of: raise Refused('grammar.type', 'only a type with its own parts can have functions', n.at)
                d.shape = 'busy'; got = self.type(t, bare=True); d.shape = 'alias'
                if not isinstance(got, Named): raise Refused('grammar.type', 'a type with its own name needs a group or alternatives', n.at)
                d.members['='] = got; d.of = [] if got.args else got.decl.of; d.ready = True; return
        if d.shape == 'busy': raise Refused('name.circle', f'{d.name} is defined by itself', n.at)
        if shallow: return
        d.ready = True; of = self.bounds(n.of, n.at); me = Named(d, tuple(of.values()))
        def parts(items):
            g = self.type(Node('group_type', n.at, dict(items=items)), of); return g.names, g.types
        if d.shape == 'record':
            if not n.type.items: raise Refused('grammar.type', 'a type needs a part', n.at)
            d.kinds[d.name] = parts(n.type.items)
        if d.shape == 'either':
            for k in n.type.kinds: d.kinds[k.path[0]] = parts(k.items) if k.items is not None else None
        for m in n.members:
            taken = m.name in d.members or d.shape == 'record' and m.name in d.kinds[d.name][0]
            if taken: raise Refused('name.twice', f'{m.name} is already a part of {d.name}', m.at)
            if d.shape == 'interface':
                if m.type.kind != 'arrow' or not m.type.params or m.type.params[0].kind != 'self_type': raise Refused('grammar.type', 'a function of an interface starts with self', m.at)
                how = m.type.params[0].how; self.mark(m.name, how == '&var', m.at)
                own = Rigid('Self', None)
                d.members[m.name] = Member(how, ('',) * (len(m.type.params) - 1), Fun(tuple(self.type(x, of, own) for x in m.type.params[1:]), self.type(m.type.gives, of, own)))
            else:
                if m.value.kind != 'function': raise Refused('grammar.file', 'a type holds only functions', m.at)
                d.members[m.name] = self.member(m, of, me)

    def mark(self, name, changes, at):
        if name.endswith('!') != changes: raise Refused('name.mark', 'a name ends in ! exactly when its first parameter is a &var', at)

    def member(self, m, of, me):
        own = self.bounds(m.of, m.at); of = {**of, **own}; ps = m.value.params
        mine = bool(ps) and ps[0].type is None
        t = self.signature(m.value, of, me)
        first = t.params[0] if t.params else None
        self.mark(m.name, isinstance(first, Ref) and first.var, m.at)
        return Member(ps[0].how if mine else None, tuple(p.name for p in ps[mine:]), Fun(t.params[mine:], t.gives), tuple(own))

    def signature(self, f, of, me=None):
        def one(i, p):
            if p.type: return self.type(p.type, of, me)
            if i or not me: raise Refused('name.unknown', 'self stands first, in a function of a type', p.at)
            return me if not p.how else Ref(p.how == '&var', me)
        return Fun(tuple(one(i, p) for i, p in enumerate(f.params)), self.type(f.gives, of, me) if f.gives else UNIT)

    def value(self, name, at):
        """The type of a definition, and its own type parameters."""
        if name in self.types: return self.types[name]
        n = self.values[name]
        if name in self.busy: raise Refused('name.circle', f'{name} is defined by itself', n.at)
        self.busy.add(name); of = self.bounds(n.of, n.at)
        if n.value.kind == 'function':
            t = self.signature(n.value, of); first = t.params[0] if t.params else None
            self.mark(name, isinstance(first, Ref) and first.var, n.at)
        else:
            if n.of: raise Refused('grammar.file', 'only a function has type parameters', n.at)
            want = self.type(n.type) if n.type else None
            t = Body(self, {}).whole(n.value, want)
        self.busy.discard(name); self.types[name] = t, tuple(of)
        return self.types[name]

    def check(self):
        for d in self.kinds.values(): self.fill(d); self.bounds(d.node.of, d.node.at)
        for name, n in self.values.items():
            self.value(name, n.at)
            if n.value.kind == 'function': Body(self, self.bounds(n.of, n.at)).function(n.value, self.types[name][0], n.value.at)
        for d in self.kinds.values():
            if d.node.kind != 'kind_of' or d.shape == 'alias': continue
            of = self.bounds(d.node.of, d.node.at); me = Named(d, tuple(of.values()))
            for m in d.node.members:
                own = {**of, **self.bounds(m.of, m.at)}
                Body(self, own, me).function(m.value, self.signature(m.value, own, me), m.at)
        for n in self.tree.items:
            if n.kind != 'rule': continue
            b = Body(self, {}); t = self.signature(Node('function', n.at, dict(params=n.params, gives=None)), {}); arm = n.body.lines[0]
            b.push()
            for p, x in zip(n.params, t.params):
                if x not in (Int, Byte) and not (isinstance(x, Named) and x.decl is CORE.kind('Bool')): raise Refused('type.mismatch', 'a rule is about Int, Byte and Bool', p.at)
                b.name(p.name, x, p.at)
            left, _ = b.use(arm.test); b.use(arm.value, left); b.finish()


def built(t, name):
    """Functions of the types that core provides."""
    d = t.decl; m = lambda how, names, params, gives: Member(how, names, Fun(params, gives))
    BOOL = CORE.kind('Bool'); option = lambda x: Named(CORE.kind('Option'), (x,)); less = m('&', ('other',), (Ref(False, t),), Named(BOOL))
    if d in (INT, BYTE, TEXT) and name in ('text', 'less'): return less if name == 'less' else m('&', (), (), Text)
    if d is BOOL and name == 'text': return m('&', (), (), Text)
    if d is INT and name == 'byte': return m('&', (), (), option(Byte))
    if d is BYTE and name == 'int': return m('&', (), (), Int)
    if d in (TEXT, LIST) and name == 'size': return m('&', (), (), Int)
    if d is TEXT: return {'get': m('&', ('at',), (Int,), option(Byte)), 'part': m('&', ('from', 'to'), (Int, Int), Text)}.get(name)
    if d is LIST:
        x = t.args[0]
        if name == 'text' and plain(x) == Byte: return m('&', (), (), Text)
        return {'get': m('&', ('at',), (Int,), option(Ref(False, x) if moves(x) else x)), 'push!': m('&var', ('item',), (x,), UNIT), 'pop!': m('&var', (), (), option(x))}.get(name)
    if d is OUTPUT: return {'print': m('&', ('text',), (Text,), UNIT), 'write': m('&', ('bytes',), (Ref(False, Named(LIST, (Byte,))),), UNIT)}.get(name)
    if d is INPUT: return {'read': m('&', (), (), Named(LIST, (Byte,)))}.get(name)

OPERATORS = {'+': 'add', '-': 'subtract', '*': 'multiply', '/': 'divide', '%': 'remainder'}
two = Fun((Int, Int), Int)
BITS = {**{n: two for n in ('both', 'either', 'differ', 'shift_left', 'shift_right', 'add', 'subtract', 'multiply')}, 'flip': Fun((Int,), Int)}


class Body:
    """Checks one function body, or one value of a file."""
    def __init__(self, file, of, me=None): self.file, self.of, self.me = file, of, me; self.scopes, self.moved, self.loops, self.gives, self.asked, self.floor = [], {}, [], None, [], 0; self.placed = {}

    def refuse(self, code, text, at): raise Refused(code, text, at if isinstance(at, tuple) else at.at)
    def bool(self): return Named(CORE.kind('Bool'))

    def whole(self, e, want):
        self.push(); t, lent = self.use(e, want); self.finish()
        return self.settled(t, e.at)
    def settled(self, t, at):
        if holds(t, lambda x: isinstance(x, Var)): self.refuse('type.unclear', 'say what type this is', at)
        return t
    def finish(self):
        for t, at in self.asked: self.settled(t, at)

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
        if self.find(name) or name in f.values or name in f.uses or name in ('stop', 'bits'): self.refuse('name.twice', f'{name} is already visible here', at)
        l = self.scopes[-1][name] = Local(name, type, var, len(self.scopes), list(lent)); self.asked.append((type, at)); return l
    def hidden(self, lent): self.scopes[-1][object()] = Local('', UNIT, False, len(self.scopes), list(lent))

    # Making types agree.
    def same(self, a, b):
        a, b = plain(a), plain(b)
        if a is b: return True
        if isinstance(a, Var) or isinstance(b, Var):
            if not isinstance(a, Var): a, b = b, a
            if holds(b, lambda x: x is a): return False
            a.link = b; return True
        if type(a) is not type(b): return False
        if isinstance(a, (Named, Any)): return a.decl is b.decl and all(map(self.same, a.args, b.args))
        if isinstance(a, Group): return (a.names == b.names or not a.names or not b.names) and len(a.types) == len(b.types) and all(map(self.same, a.types, b.types))
        if isinstance(a, Fun): return len(a.params) == len(b.params) and all(map(self.same, a.params, b.params)) and self.same(a.gives, b.gives)
        if isinstance(a, Ref): return a.var == b.var and self.same(a.of, b.of)
        return a == b
    def agree(self, have, want, at):
        have, want = plain(have), plain(want)
        if isinstance(have, Never): return want
        if isinstance(want, Any) and not isinstance(have, Var) and not (isinstance(have, Any) and have.decl is want.decl): self.can_be_any(want.decl, at); self.fits_interface(have, want.decl, want.args, at); return want
        if isinstance(have, Ref) and isinstance(want, Ref) and have.var and not want.var: have = Ref(False, have.of)
        if self.same(have, want): return want
        hint = '; write &' if isinstance(want, Ref) and not isinstance(have, Ref) else ''
        self.refuse('type.mismatch', f'{show(want)} is needed here, this is {show(have)}{hint}', at)

    def can_be_any(self, decl, at):
        """Behind `any` nobody knows which type stands there, so no function may speak of it."""
        decl.home.fill(decl)
        for name, m in decl.members.items():
            if replace(m.type, {'Self': UNIT}) != m.type: self.refuse('type.interface', f'{name} of {decl.name} speaks of Self, so no value can be any {decl.name}', at)
    def fits_interface(self, t, decl, args, at):
        t = plain(t); decl.home.fill(decl)
        if isinstance(t, Var): return self.refuse('type.unclear', 'say what type this is', at)
        by = {n: a for (n, _), a in zip(decl.of, args)}; by['Self'] = t
        if isinstance(t, (Rigid, Any)) and (t.bound if isinstance(t, Rigid) else t.decl) is decl: return
        for name, m in decl.members.items():
            have = self.member(t, name)
            if not have or have.how != m.how or have.of or not self.same(have.type, replace(m.type, by)): self.refuse('type.interface', f'{show(t)} does not fit {decl.name}: it needs {name}: {show(replace(m.type, by))}', at)

    def member(self, t, name):
        t = plain(t)
        if isinstance(t, Named) and t.decl.home:
            t.decl.home.fill(t.decl); m = t.decl.members.get(name); by = {n: a for (n, _), a in zip(t.decl.of, t.args)}
        elif isinstance(t, (Rigid, Any)):
            d = t.bound if isinstance(t, Rigid) else t.decl
            if not d: return None
            d.home.fill(d); m = d.members.get(name); by = {'Self': t, **({n: a for (n, _), a in zip(d.of, t.args)} if isinstance(t, Any) else {})}
        elif isinstance(t, Named): return built(t, name)
        else: return None
        if not m: return built(t, name) if isinstance(t, Named) else None
        return Member(m.how, m.names, replace(m.type, by), m.of)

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
        if p.through == '&': return list(p.lent)
        return [Loan(p.root or Local('', p.type, False, 1 << 30), p.path, var, p.through == '&var'), *p.lent]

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
        if not self.says_which(at): self.hidden([Loan(x.root, x.path, False, x.through) for x in lent])
        return before + lent

    # Places.
    def kept(self, e):
        """The place of a value that a file defines. It can be read and lent, and never moves."""
        if e.kind == 'name' and not self.find(e.name): f, name = self.file, e.name
        elif e.kind == 'part' and (f := self.module(e.of)) and not e.name.startswith('_'): name = e.name
        else: return None
        if name not in f.values or f.values[name].value.kind == 'function': return None
        t, _ = f.value(name, e.at); return Place(t, f.owners.setdefault(name, Local(name, t, False, 0)), ('',))
    def is_place(self, e): return self.kept(e) is not None or e.kind == 'name' and self.find(e.name) is not None or e.kind in ('part', 'index') and self.is_place(e.of) and not isinstance(plain(self.place(e.of).type), Mod)
    def place(self, e):
        if e.kind == 'name' and (l := self.find(e.name)): return Place(l.type, l, (), l.var, '', l.lent)
        if (p := self.kept(e)): return p
        if e.kind in ('part', 'index'): return self.step(self.place(e.of), e)
        t, lent = self.use(e); return Place(t, None, (), False, '', lent)
    def through(self, p): t = plain(p.type); return Place(t.of, p.root, p.path, t.var and not p.reads, '&' if p.through == '&' or not t.var else '&var', p.lent, p.fixed)
    def follow(self, p):
        """Through references, and into a shared value."""
        t = plain(p.type)
        while isinstance(t, Ref) or isinstance(t, Named) and t.decl is SHARED:
            p = self.through(p) if isinstance(t, Ref) else Place(t.args[0], p.root, p.path, False, p.through, p.lent, True)
            t = plain(p.type)
        return p
    def step(self, p, e):
        p = self.follow(p); t = plain(p.type)
        if e.kind == 'index':
            self.push(); self.hidden([Loan(p.root, p.path, False, True)] if p.root else []); self.use(e.which, Int); self.pop()
            if t == Text: return Place(Byte, None)
            if isinstance(t, Var): self.refuse('type.unclear', 'say what type this is', e)
            if not isinstance(t, Named) or t.decl is not LIST: self.refuse('type.mismatch', f'{show(t)} has no items', e)
            return Place(t.args[0], p.root, p.path + ('[]',), p.can, p.through, p.lent, p.fixed)
        got = self.part_type(t, e.name)
        if not got: self.refuse('type.unclear' if isinstance(t, Var) else 'part.unknown', f'{show(t)} has no part {e.name}', e)
        return Place(got, p.root, p.path + (e.name,), p.can, p.through, p.lent, p.fixed)
    def part_type(self, t, name):
        t = plain(t)
        if t == Named(SYSTEM): return {'out': Named(OUTPUT), 'error': Named(OUTPUT), 'input': Named(INPUT)}.get(name)
        if isinstance(t, Group): return dict(zip(t.names, t.types)).get(name)
        if isinstance(t, Named) and t.decl.home:
            t.decl.home.fill(t.decl)
            if t.decl.shape == 'record': names, types = t.decl.kinds[t.decl.name]; by = {n: a for (n, _), a in zip(t.decl.of, t.args)}; return replace(dict(zip(names, types))[name], by) if name in names else None

    # Values. `use` takes the value: it copies or moves. `look` only reads it.
    def use(self, e, want=None):
        want = plain(want) if want is not None else None
        if self.is_place(e):
            p = self.place(e); t = plain(p.type)
            if isinstance(t, Ref) and isinstance(want, Ref) or isinstance(t, Ref) and (want is None or isinstance(want, Var)):
                if t.var and isinstance(want, Ref) and not want.var: t = Ref(False, t.of)
                q = self.follow(p); lent = self.lend(q, t.var, e)
                if want is not None: t = self.agree(t, want, e)
                return t, lent
            if isinstance(t, Ref): p = self.follow(p); t = plain(p.type); e.parts['read'] = True
            if want is not None: got = self.agree(t, want, e)
            else: got = t
            if moves(t):
                if p.through or p.path: self.refuse('move.part', 'a value cannot move out of here; copy it or use a reference', e)
                self.access(p, 'move', e); self.moved[p.root] = e.at
            else: self.access(p, 'read', e)
            return got, list(p.lent) if keeps(t) else []
        t, lent = getattr(self, '_' + e.kind)(e, want); t = plain(t)
        if want is not None:
            if isinstance(t, Ref) and not isinstance(want, (Ref, Var)) and not moves(t.of): t = plain(t.of); e.parts['read'] = True
            t = self.agree(t, want, e)
        return t, lent
    def look(self, e, want=None):
        if self.is_place(e): p = self.placed[id(e)] = self.follow(self.place(e)); self.access(p, 'read', e); t = p.type
        else: t, _ = self.use(e, want); t = bare(t)
        return self.agree(t, want, e) if want is not None else plain(t)
    def test(self, e):
        """A condition. Its names land in the current scope."""
        if e.kind == 'and': self.test(e.a); self.test(e.b)
        elif e.kind == 'fits': self.looks(e.value, [e.pattern])
        else: self.look(e, self.bool())
    def closed(self, e): self.push(); self.test(e); self.pop(); return self.bool(), []
    _not = lambda self, e, _: self.closed(e.a)
    _parens = lambda self, e, _: self.closed(e.of)
    _and = _fits = lambda self, e, _: self.closed(e)
    def _or(self, e, _): self.closed(e.a); before = dict(self.moved); self.closed(e.b); self.moved.update(before); return self.bool(), []

    def _number(self, e, want):
        if want == Byte:
            if not 0 <= e.value < 256: self.refuse('text.number_size', 'a Byte goes from 0 to 255', e)
            e.parts['byte'] = True; return Byte, []
        return Int, []
    def _character(self, e, _): return Byte, []
    def _text(self, e, _):
        for p in e.value:
            if isinstance(p, bytes): continue
            t, _ = self.block(p, None); t = bare(t)
            if isinstance(t, Var): self.refuse('type.unclear', 'say what type this is', p)
            m = self.member(t, 'text')
            if not m or m.how != '&' or m.type.params or not self.same(m.type.gives, Text): self.refuse('type.interface', f'{show(t)} has no text()', p)
        return Text, []
    def _any(self, e, _): self.refuse('grammar.value', '_ is not a value', e)
    def _block(self, e, want): return self.block(e, want)
    def _return(self, e, _):
        if self.gives is None: self.refuse('grammar.value', 'there is no function to return from', e)
        if e.value: _, lent = self.use(e.value, self.gives); self.leaves(lent, self.floor + 1, e)
        else: self.agree(UNIT, self.gives, e)
        return NEVER, []
    def _break(self, e, _):
        if not self.loops: self.refuse('loop.outside', 'there is no loop here', e)
        self.loops[-1]['breaks'].append(dict(self.moved)); return NEVER, []
    def _continue(self, e, _):
        if not self.loops: self.refuse('loop.outside', 'there is no loop here', e)
        self.round(self.loops[-1]); return NEVER, []
    def round(self, loop):
        for l, at in self.moved.items():
            if l not in loop['before'] and l.depth <= loop['depth']: self.refuse('move.used', f'{l.name} moves here and is needed again in the next round', at)

    def _name(self, e, want):
        f = self.file
        if e.name == 'stop': return Fun((Text,), NEVER), []
        if e.name in f.uses: return Mod(f.uses[e.name]), []
        if e.name not in f.values: self.refuse('name.unknown', f'{e.name} is not defined', e)
        t, of = f.value(e.name, e.at); return self.fresh(t, of, f.values[e.name].of, f, e), []
    def fresh(self, t, names, of, home, at):
        if not names: return t
        by = {n: Var() for n in names}
        for n, bound in of:
            if bound: self.later(by[n], home.kind(bound), at)
        return replace(t, by)
    def later(self, var, decl, at): self.wants = getattr(self, 'wants', []); self.wants.append((var, decl, at))
    def settle(self):
        for v, d, at in getattr(self, 'wants', []): self.fits_interface(v, d, (), at)
        self.wants = []

    def _function(self, e, want):
        t = self.file.signature(e, self.of, self.me); saved = self.gives, self.loops, self.floor, dict(self.moved)
        names = [s for s in self.scopes]; self.gives, self.loops, self.floor = t.gives, [], len(self.scopes); self.frame = names
        used = self.captured(e, set())
        lent = []
        for l in used: p = Place(l.type, l, (), False, '', l.lent); q = self.follow(p); lent += self.lend(q, False, e)
        # Inside, the names around are only read.
        hid = [(l, l.var, l.type) for l in used]
        for l in used:
            l.var = False
            if isinstance(plain(l.type), Ref) and plain(l.type).var: l.type = Ref(False, plain(l.type).of)
        before = set(self.moved); self.function(e, t, e.at)
        for l, at in self.moved.items():
            if l not in before: self.refuse('move.part', f'{l.name} belongs to the function around; copy it', at)
        for l, v, x in hid: l.var, l.type = v, x
        self.gives, self.loops, self.floor, self.moved = saved
        return t, lent
    def captured(self, n, out):
        if isinstance(n, Node):
            if n.kind == 'name' and (l := self.find(n.name)) and l not in out: out.add(l)
            for v in n.parts.values(): self.captured(v, out)
        elif isinstance(n, (list, tuple)):
            for v in n: self.captured(v, out)
        return out

    def _list(self, e, want):
        item = want.args[0] if isinstance(want, Named) and want.decl is LIST else Var(); lent = []
        self.push()
        for x in e.items: lent = self.waits(lent, self.use(x, item)[1], x)
        self.pop()
        return Named(LIST, (item,)), lent
    def _group(self, e, want):
        wants = want.types if isinstance(want, Group) and len(want.types) == len(e.items) else [None] * len(e.items)
        got = []; lent = []; self.push()
        for (_, x), w in zip(e.items, wants): got.append(self.use(x, w)); lent = self.waits(lent, got[-1][1], x)
        self.pop(); names = tuple(n for n, _ in e.items if n)
        return Group(names, tuple(t for t, _ in got)), lent
    def _range(self, e, _): self.refuse('type.mismatch', 'a range stands only after in', e)
    def _lend(self, e, want):
        if not self.is_place(e.of) and not e.var:
            t, lent = self.use(e.of, want.of if isinstance(want, Ref) else None)
            if not isinstance(plain(t), Ref): return Ref(False, t), [Loan(Local('', t, False, 1 << 30), (), False), *lent]
        p = self.place(e.of)
        # What is in a `Shared` only reads, but a name that holds one can be given another.
        while e.var and isinstance(plain(p.type), Ref): p = self.through(p)
        if not e.var: p = self.follow(p)
        if p.root is None and e.var: self.refuse('grammar.place', 'only a name, or a part of one, can be changed or lent', e)
        return Ref(e.var, p.type), self.lend(p, e.var, e)
    def _negate(self, e, want):
        t = self.look(e.a) if not self.is_place(e.a) else plain(self.follow(self.place(e.a)).type)
        if t == Int: self.look(e.a, Int) if self.is_place(e.a) else None; return Int, []
        return self.operator(t, 'negate', [], e)
    def operator(self, t, name, others, e):
        """An operator on a type with the function for it."""
        if isinstance(t, Var): self.refuse('type.unclear', 'say what type this is', e)
        m = self.member(t, name)
        if not m or len(m.type.params) != len(others): self.refuse('type.mismatch', f'{show(t)} has no {name}', e)
        for x in others: self.use(x, m.type.params[0]) if not isinstance(plain(m.type.params[0]), Ref) else self.look(x, plain(m.type.params[0]).of)
        return m.type.gives, []
    def _operator(self, e, want):
        a, b, op = e.a, e.b, e.op; number = lambda x: x.kind == 'number'
        hope = want if op in OPERATORS and want in (Int, Byte) else None
        if op in ('==', '!='):
            if number(a) and not number(b): t = self.look(b); self.look(a, t)
            else:
                t = self.look(a); deep = holds(t, lambda x: isinstance(x, Ref)); self.push(); self.hold(a); u = self.look(b, None if deep else t); self.pop()
                if not self.same(unref(t), unref(u)): self.agree(u, t, b)
            if isinstance(plain(t), Var): self.refuse('type.unclear', 'say what type this is', e)
            if holds(t, lambda x: isinstance(x, (Fun, Any, Rigid)) or x in (Named(OUTPUT), Named(INPUT))): self.refuse('type.equal', f'{show(t)} cannot be compared', e)
            return self.bool(), []
        if number(a) and not number(b): t = self.look(b); self.look(a, t if t in (Int, Byte) else None); first = None
        else: t = self.look(a, hope) if not self.is_place(a) else plain(self.follow(self.place(a)).type); first = a
        if t in (Int, Byte) or t == Text and op not in OPERATORS:
            if first is not None and self.is_place(a): self.look(a)
            if first is not None: self.push(); self.hold(a); self.look(b, t); self.pop()
            return (t if op in OPERATORS else self.bool()), []
        if op in OPERATORS:
            m = self.member(t, OPERATORS[op])
            self.push()
            if m and m.how == '' and moves(t) and self.is_place(a): self.use(a)
            elif self.is_place(a): self.look(a)
            self.hold(a)
            got = self.operator(t, OPERATORS[op], [b], e); self.pop(); return got
        self.push()
        if self.is_place(a): self.look(a); self.hold(a)
        self.operator(t, 'less', [b], e); self.pop(); return self.bool(), []
    def _index(self, e, _):
        p = self.step(self.place(e.of), e)
        if moves(p.type): self.refuse('move.part', 'a value cannot move out of here; copy it or use a reference', e)
        return p.type, []

    def _part(self, e, want):
        path = self.module(e.of)
        if path:
            if e.name.startswith('_'): self.refuse('name.private', f'{e.name} is private to its file', e)
            if e.name[0].isupper(): return self.alternative(path.alternatives.get(e.name), e.name, e)
            if e.name not in path.values: self.refuse('name.unknown', f'{e.name} is not defined there', e)
            t, of = path.value(e.name, e.at); return self.fresh(t, of, path.values[e.name].of, path, e), []
        if self.bits(e): 
            if e.name not in BITS: self.refuse('name.unknown', f'{e.name} is not in bits', e)
            return BITS[e.name], []
        d = self.type_named(e.of)
        if d:
            m = d.members.get(e.name)
            if not m or m.how is not None: self.refuse('part.unknown', f'{d.name} has no function {e.name} of its own', e)
            by = {n: Var() for n, _ in d.of}; return self.fresh(replace(m.type, by), m.of, [], d.home, e), []
        p = self.step(self.place(e.of), e)
        if moves(p.type) and p.lent + [1]: 
            if p.root is None and p.through == '': return p.type, p.lent
            self.refuse('move.part', 'a value cannot move out of here; copy it or use a reference', e)
        return p.type, list(p.lent) if keeps(p.type) else []
    def module(self, e): return self.file.uses.get(e.name) if e.kind == 'name' and not self.find(e.name) else None
    def bits(self, e): return e.of.kind == 'name' and e.of.name == 'bits' and not self.find('bits')
    def type_named(self, e):
        d = None
        if e.kind == 'kind': d = self.file.kind(e.name)
        elif e.kind == 'part' and e.name[0].isupper() and (f := self.module(e.of)): d = f.kinds.get(e.name)
        if not d or not d.home: return None
        d.home.fill(d); return d.members['='].decl if d.shape == 'alias' else d

    def _kind(self, e, want): return self.alternative(self.file.owner(e.name), e.name, e)
    def alternative(self, d, name, at, items=None):
        if not d: self.refuse('name.unknown', f'{name} is not an alternative of any type here', at)
        d.home.fill(d)
        name = name if name in d.kinds else d.name  # a second name of a record makes that record
        k = d.kinds[name]; at.parts.update(decl=d, real=name); vars = tuple(Var() for _ in d.of); t = Named(d, vars); by = {n: v for (n, _), v in zip(d.of, vars)}
        if k is None:
            if items is not None: self.refuse('call.count', f'{name} holds nothing', at)
            return t, []
        if items is None: self.refuse('call.count', f'{name} needs its parts', at)
        return t, by, k
    def build(self, d, name, e, want):
        got = self.alternative(d, name, e, e.items)
        t, by, (names, types) = got; e.parts['names'] = names
        second = (self.module(e.of.of) if e.of.kind == 'part' else self.file).kind(name)
        if second and second.shape == 'alias' and second.members['='].args: self.agree(t, second.members['='], e)
        if isinstance(want, Named) and want.decl is d: self.same(t, want) if not holds(want, lambda x: isinstance(x, Any)) else [self.same(a, b) for a, b in zip(t.args, want.args)]
        return t, self.arguments(names, [replace(x, by) for x in types], e.items, e)

    def _shared(self, e):
        if len(e.items) != 1: self.refuse('call.count', 'Shared takes one value', e)
        t, lent = self.use(e.items[0][1]); return Named(SHARED, (t,)), lent

    def arguments(self, names, types, items, e, lender=None):
        """Checks what is passed and gives the loans that come along."""
        if len(items) != len(types):
            for n, x in items:
                if n and n not in names: self.refuse('call.name', f'there is no {n} here', x)
            self.refuse('call.count', f'{len(types)} values are needed, not {len(items)}', e)
        seen, loans = set(), []; self.push()
        for i, (n, x) in enumerate(items):
            if n:
                if n not in names: self.refuse('call.name', f'there is no {n} here', x)
                i = names.index(n)
            if i in seen: self.refuse('group.twice', f'{names[i]} is given twice', x)
            seen.add(i); t, lent = self.use(x, types[i])
            loans = self.waits(loans, lent, x)
        self.pop()
        for i, (n, x) in enumerate(items):
            t = plain(types[names.index(n) if n else i])
            if isinstance(t, Ref) and t.var and keeps(t.of) and x.kind == 'lend' and self.is_place(x.of): self.keep(self.place(x.of), [l for l in loans if l.root is not self.place(x.of).root], x)
        return loans
    def keep(self, p, lent, at):
        """These loans now live in this place."""
        if p.root and lent: self.leaves(lent, p.root.depth + 1, at); p.root.lent = p.root.lent + [l for l in lent if l not in p.root.lent]

    def _call(self, e, want):
        f = e.of
        if f.kind == 'kind':
            if f.name == 'Shared': return self._shared(e)
            return self.build(self.file.owner(f.name), f.name, e, want)
        if f.kind == 'part':
            m = self.module(f.of)
            if m and f.name.lstrip('_')[:1].isupper():
                if f.name.startswith('_'): self.refuse('name.private', f'{f.name} is private to its file', f)
                return self.build(m.alternatives.get(f.name) or (m.owner(f.name) if f.name in m.kinds else None), f.name, e, want)
            if not m and not self.bits(f) and not self.type_named(f.of): return self.dot(e, f, want)
        t, lent = self.use(f) if not self.is_place(f) else (self.look(f), list(self.place(f).lent)); t = plain(t)
        if not isinstance(t, Fun): self.refuse('type.unclear' if isinstance(t, Var) else 'call.function', f'{show(t)} is not a function', e)
        names = self.names_of(f)
        if want is not None and not isinstance(want, Var) and not isinstance(plain(t.gives), (Never, Ref, Any)) and not holds(want, lambda x: isinstance(x, Any)): self.same(t.gives, want) if self.could(t.gives, want) else None
        lent += self.arguments(names or ('',) * len(t.params), t.params, e.items, e); self.settle()
        return t.gives, lent if keeps(t.gives) else []
    def could(self, a, b):
        """Whether two types can agree, without deciding anything."""
        a, b = plain(a), plain(b)
        if isinstance(a, Var) or isinstance(b, Var): return True
        if type(a) is not type(b): return False
        if isinstance(a, (Named, Any)): return a.decl is b.decl and all(map(self.could, a.args, b.args))
        if isinstance(a, Group): return len(a.types) == len(b.types) and all(map(self.could, a.types, b.types))
        return a == b
    def names_of(self, f):
        n = None
        if f.kind == 'name' and (l := self.find(f.name)): return l.params
        if f.kind == 'name': n = self.file.values.get(f.name)
        elif f.kind == 'part' and (m := self.module(f.of)): n = m.values.get(f.name)
        elif f.kind == 'part' and (d := self.type_named(f.of)): return d.members[f.name].names
        return tuple(p.name for p in n.value.params) if n and n.value.kind == 'function' else None

    def dot(self, e, f, want):
        p = self.place(f.of); q = p; t = plain(p.type)
        if f.name == 'copy' and not e.items: self.access(p, 'read', f); return bare(t), list(p.lent) if keeps(bare(t)) else []
        if isinstance(t, Named) and t.decl is SHARED: q = self.follow(p)
        q = self.follow(p); t = plain(q.type); part = self.part_type(t, f.name)
        if part:
            if not isinstance(plain(part), Fun): self.refuse('call.function', f'{f.name} is not a function', e)
            self.access(q, 'read', f); self.arguments(('',) * len(part.params), part.params, e.items, e); return part.gives, list(p.lent)
        m = self.member(t, f.name)
        if not m or m.how is None:
            if isinstance(t, Var): self.refuse('type.unclear', 'say what type this is', f)
            self.refuse('part.unknown', f'{show(t)} has no {f.name}', f)
        sig = self.fresh(m.type, m.of, [], None, e)
        lent = self.arguments(m.names if any(m.names) else ('',) * len(sig.params), sig.params, e.items, e); self.settle()
        if m.how == '':
            if self.is_place(f.of): self.use(f.of, t if not isinstance(plain(p.type), Ref) else None) if not isinstance(plain(p.type), Ref) else self.refuse('move.part', 'this takes the value, and here is only a reference', f) if moves(t) else None
            if self.is_place(f.of):
                for old in lent: self.clash(old, q.root, q.path, 'move' if moves(t) else 'read', f)
            return sig.gives, lent + list(p.lent) if keeps(sig.gives) else []
        if m.how == '&var' and q.root is None: self.refuse('grammar.place', 'only a name, or a part of one, can be changed', f)
        mine = self.lend(q, m.how == '&var', f)
        for old in lent:
            for new in mine: self.clash(old, new.root, new.path, m.how, f)
        if m.how == '&var' and keeps(t): self.keep(q, lent, f)
        return sig.gives, lent + mine if keeps(sig.gives) else []

    def _pass(self, e, _):
        got, lent = self.use(e.of); t = bare(got); gives = plain(self.gives) if self.gives is not None else None
        name = t.decl.name if isinstance(t, Named) and t.decl.home is CORE else ''
        if name not in ('Option', 'Result'): self.refuse('pass.type', f'? needs an Option or a Result, this is {show(t)}', e)
        if isinstance(plain(got), Ref) and moves(t): self.refuse('move.part', 'a value cannot move out of here; copy it or use a reference', e)
        if not isinstance(gives, Named) or gives.decl is not t.decl: self.refuse('pass.type', f'this function does not give {show(t)}', e)
        if name == 'Result': self.agree(t.args[1], gives.args[1], e)
        return t.args[0], lent

    # Looking inside.
    def looks(self, value, patterns, lends=None):
        """Binds the names of patterns that look inside a value; gives the type looked at."""
        var = value.kind == 'lend' and value.var; stays = self.is_place(value) or value.kind == 'lend'
        if value.kind == 'lend': p = self.follow(self.place(value.of)); lent = self.lend(p, value.var, value); p.type = plain(p.type); on = False
        elif stays:
            p = self.follow(self.place(value)); self.access(p, 'read', value); on = not p.reads and changing(p.type)
            lent = self.lent_on(p, value) if on else self.lend(p, False, value)
        else:
            t, lent = self.use(value); p = Place(bare(t), None); stays = isinstance(plain(t), Ref); on = stays and plain(t).var
        if lends is not None: lends[:] = lent
        for x in patterns: self.bind(x, p.type, 'var' if var else 'on' if on else 'ref' if stays else '', lent)
        return plain(p.type)
    def bind(self, p, t, how, lent, top=True):
        t = plain(t); k = p.kind
        if k == 'any': return
        if k == 'bind':
            if how == 'var': t = t if isinstance(t, Ref) else Ref(True, t)
            elif how and isinstance(t, Ref): t = t if how == 'on' else Ref(False, t.of)
            elif how and moves(t): t = Ref(False, t)
            self.name(p.name, t, p.at, lent=lent if keeps(t) else ()); return
        while isinstance(t, Ref): how = (how or 'on') if t.var and how != 'ref' else 'ref'; t = plain(t.of)
        if k == 'literal':
            if p.type == 'Int' and t == Byte:
                if not 0 <= p.value < 256: self.refuse('text.number_size', 'a Byte goes from 0 to 255', p)
            else: self.agree({'Int': Int, 'Byte': Byte, 'Text': Text}[p.type], t, p)
            return
        if k == 'ways':
            found = []
            for w in p.ways: self.push(); self.bind(w, t, how, lent); found.append(self.scopes.pop())
            for f in found[1:]:
                if f.keys() != found[0].keys(): self.refuse('pattern.names', 'joined patterns bind the same names', p)
                for n in f: self.agree(f[n].type, found[0][n].type, p)
            for n, l in found[0].items(): self.name(n, l.type, p.at, lent=l.lent)
            return
        if k == 'group':
            if isinstance(t, Var): self.agree(Group((), tuple(Var() for _ in p.items)), t, p); t = plain(t)
            if not isinstance(t, Group): self.refuse('type.mismatch', f'{show(t)} is not a group', p)
            names, types = t.names, t.types
        else:
            d = self.shape_owner(p); made = Named(d, tuple(Var() for _ in d.of)); self.agree(made, t, p); inner = d.kinds[p.real]
            if inner is None:
                if p.items is not None: self.refuse('pattern.count', f'{p.path[-1]} holds nothing', p)
                return
            if p.items is None: self.refuse('pattern.count', f'{p.path[-1]} holds {len(inner[1])} parts', p)
            by = {n: a for (n, _), a in zip(d.of, made.args)}; names, types = inner[0], [replace(x, by) for x in inner[1]]
        if len(p.items) != len(types): self.refuse('pattern.count', f'{len(types)} parts are needed', p)
        order = []
        for i, (n, x) in enumerate(p.items):
            if n and n not in names: self.refuse('part.unknown', f'there is no part {n}', x)
            i = names.index(n) if n else i
            if i in order: self.refuse('group.twice', 'a part is given twice', x)
            order.append(i); self.bind(x, types[i], how, lent)
        p.parts['order'] = order
    def shape_owner(self, p):
        f = self.file
        for step in p.path[:-1]:
            if step not in f.uses: self.refuse('name.unknown', f'{step} is not a module here', p)
            f = f.uses[step]
        name = p.path[-1]
        if f is not self.file and name.startswith('_'): self.refuse('name.private', f'{name} is private to its file', p)
        d = f.owner(name) if f is self.file or name in f.kinds or name in f.alternatives else None
        if not d: self.refuse('name.unknown', f'{name} is not an alternative of any type here', p)
        p.parts['real'] = name if name in d.kinds else d.name; return d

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

    def _choose(self, e, want):
        out = want if want is not None else Var(); before = dict(self.moved); after = {}; lent = []; rows = []; alive = False; t = None; given = []
        # The value is looked at once; each choice binds its own names.
        first = True
        for c in e.choices:
            self.push(); saved = dict(self.moved)
            if first: t = self.looks(e.value, [c.pattern], given); first = False
            else: self.moved = dict(before); t = self.looks(e.value, [c.pattern], given)
            if self.covers(rows, c.pattern, t): self.refuse('choose.never', 'the choices above already cover this', c)
            if c.test: self.choice_test(c.test, given); before.update({l: at for l, at in self.moved.items() if l not in self.scopes[-1].values()})
            else: rows.append(self.row(c.pattern))
            if c.value.kind == 'change': self.line(c.value); got, l = UNIT, []; self.agree(UNIT, out, c)
            else: got, l = self.use(c.value, out)
            self.leaves(l, len(self.scopes), c); self.pop()
            if not isinstance(plain(got), Never) and not self.never(c.value): alive = True; after.update(self.moved)
            lent += l
        if not e.choices: self.refuse('choose.missing', 'no case is covered', e)
        gone = self.missing([[r] for r in rows], [t])
        if gone is not None: self.refuse('choose.missing', f'{gone[0]} is not covered', e)
        self.moved = after if alive else before
        return (out if alive else NEVER), lent
    def choice_test(self, test, lent):
        """The test of a choice. When it fails the choices below look at the same value, so that stays as it is."""
        names = [l for l in self.scopes[-1].values() if l.name]; self.hidden(lent); held = list(self.scopes[-1].values())[-1]
        self.test(test); held.lent = []
        for l in names:
            if l in self.moved: self.refuse('move.part', f'{l.name} is still needed when this test fails; copy it or use a reference', self.moved[l])
    def never(self, e): return e.kind in ('return', 'break', 'continue')

    # Blocks and lines.
    def block(self, node, want, scope=True):
        if scope: self.push()
        want = plain(want) if want is not None else None; out = want if want is not None else Var(); lent, arms, ended, last, exits = [], [], False, UNIT, []
        for i, line in enumerate(node.lines):
            if ended: self.refuse('line.never', 'this line can never run', line)
            final = i == len(node.lines) - 1
            if line.kind == 'arm':
                self.push(); self.test(line.test); saved = dict(self.moved)
                unit = want == UNIT
                got, l = self.use(line.value, None if unit else out)
                if not isinstance(plain(got), Never) and not self.gone(line.value, got):
                    arms.append(line); self.leaves(l, len(self.scopes), line); lent += l; exits.append(dict(self.moved))
                    if unit: self.refuse('arm.nowhere', 'this block has no value; say return, break or continue, or use if', line)
                self.moved = {k: v for k, v in saved.items()}; self.pop(); last = UNIT; valued = False
            elif line.kind in ('define', 'variable', 'change', 'if', 'loop', 'each'): ended = self.line(line); last = NEVER if ended else UNIT
            else:
                if final and want != UNIT: last, l = self.use(line, out); lent += l
                else:
                    last, _ = self.use(line)
                    if plain(last) != UNIT and not isinstance(plain(last), Never):
                        if isinstance(plain(last), Var): self.agree(last, UNIT, line)
                        else: self.refuse('line.unused', f'this {show(last)} is not used; say _ = ... to drop it', line)
                ended = isinstance(plain(last), Never) or self.never(line)
                if ended: last = NEVER
        value = bool(node.lines) and node.lines[-1].kind not in ('arm', 'define', 'variable', 'change', 'if', 'loop', 'each')
        if not ended and not value:
            if arms: self.refuse('block.value', 'no value is given when no arm holds', node.lines[-1])
            if want is not None and not isinstance(want, Var) and want != UNIT: self.refuse('block.value', f'this block has to give {show(want)}', node)
            if isinstance(plain(out), Var): self.same(out, UNIT)
        if arms and plain(out) == UNIT: self.refuse('arm.nowhere', 'this block has no value; say return, break or continue, or use if', arms[0])
        if not ended:
            for m in exits: self.moved.update(m)
        elif exits:
            self.moved = {}
            for m in exits: self.moved.update(m)
        if scope: self.leaves(lent, len(self.scopes), node); self.pop()
        return (NEVER if ended and not arms else out), lent
    def gone(self, e, t): return self.never(e)

    def line(self, line):
        """A line without a value. Gives whether nothing can follow it."""
        k = line.kind
        if k == 'variable':
            want = self.file.type(line.type, self.of, self.me) if line.type else None; t, lent = self.use(line.value, want)
            if isinstance(plain(t), Never): self.refuse('line.never', 'this never gives a value', line)
            if isinstance(plain(t), Ref) and plain(t).var: self.refuse('type.mismatch', 'a &var is kept by a name that does not change', line)
            self.leaves(lent, len(self.scopes) + 1, line); self.name(line.name, t, line.at, True, lent)
        elif k == 'define': return self.define(line)
        elif k == 'change':
            p = self.place(line.place) if self.is_place(line.place) else None
            if p is None or p.root and p.root.depth == 0:
                if p is None and line.place.kind == 'name' and not self.find(line.place.name) and line.place.name not in self.file.values: self.refuse('name.unknown', f'{line.place.name} is not defined', line.place)
                self.refuse('change.fixed', 'this cannot be changed', line.place)
            while isinstance(plain(p.type), Ref) and plain(p.type).var: p = self.through(p)
            if not p.can: self.refuse('change.fixed', f'{p.root.name if p.root else "this"} is not a var', line.place)
            t, lent = self.use(line.value, p.type)
            if not p.path and not p.through: self.moved.pop(p.root, None)
            self.access(p, 'change', line)
            if keeps(p.type): self.keep(p, lent, line)
        elif k == 'if':
            self.push(); self.test(line.test); before = dict(self.moved); t, _ = self.block(line.body, UNIT); self.pop(); one = self.moved; self.moved = before
            a = isinstance(plain(t), Never); b = False
            if line.other: b = self.line(line.other) if line.other.kind == 'if' else isinstance(plain(self.block(line.other, UNIT)[0]), Never)
            other = self.moved; self.moved = {**({} if a else one), **({} if b else other)}
            return a and b
        elif k in ('loop', 'each'): return self.loop(line)
        return False

    def define(self, line):
        want = self.file.type(line.type, self.of, self.me) if line.type else None; left = line.left
        if left.kind in ('bind', 'any'):
            t, lent = self.use(line.value, want)
            if isinstance(plain(t), Never): self.refuse('line.never', 'this never gives a value', line)
            if line.otherwise: self.refuse('choose.never', 'a name always fits, so the else is never reached', line)
            self.leaves(lent, len(self.scopes) + 1, line)
            if left.kind == 'bind':
                l = self.name(left.name, t, left.at, lent=lent)
                if line.value.kind == 'function': l.params = tuple(p.name for p in line.value.params)
            return False
        t, lent = self.use(line.value, want); self.push(); self.bind(left, t, ('on' if plain(t).var else 'ref') if isinstance(plain(t), Ref) else '', lent); t = bare(t); found = self.scopes.pop()
        always = self.covers([self.row(left)], Node('any', left.at), t)
        if always and line.otherwise: self.refuse('choose.never', 'this pattern always fits, so the else is never reached', line)
        if not always and not line.otherwise: self.refuse('pattern.may_fail', 'this pattern may not fit; add else => ...', line)
        for n, l in found.items():
            if isinstance(n, str): self.leaves([x for x in l.lent if x.root.depth == 1 << 30], len(self.scopes) + 1, line); self.name(n, l.type, left.at, lent=l.lent)
        return False

    def loop(self, line):
        self.push(); depth = len(self.scopes) - 1; state = dict(before=dict(self.moved), depth=depth, breaks=[])
        if line.kind == 'each':
            v = line.over
            if v.kind == 'range': self.look(v.a, Int); self.look(v.b, Int); self.name(line.name, Int, line.name_at)
            else:
                var = v.kind == 'lend' and v.var; stays = self.is_place(v) or v.kind == 'lend'; item = None
                if stays: p = self.follow(self.place(v.of if v.kind == 'lend' else v)); t = plain(p.type)
                else: t, lent = self.use(v); stays = isinstance(plain(t), Ref); p = self.follow(Place(t, None)); t = plain(p.type)
                if isinstance(t, Var): self.refuse('type.unclear', 'say what type this is', v)
                if t == Text: item = Byte; self.look(v)
                elif isinstance(t, Named) and t.decl is LIST:
                    item = plain(t.args[0]); given = isinstance(item, Ref) and item.var
                    if self.is_place(v) or v.kind == 'lend': lent = self.lent_on(p, v) if given and not var and not p.reads else self.lend(p, var, v)
                    self.hidden(lent)
                    if given and stays and not var and p.reads: item = Ref(False, item.of)
                    if var: item = Ref(True, item)
                    elif stays and moves(item): item = Ref(False, item)
                else:
                    m = self.member(t, 'next!'); gives = plain(m.type.gives) if m else None
                    if not m or m.how != '&var' or m.type.params or not isinstance(gives, Named) or gives.decl is not CORE.kind('Option'): self.refuse('type.mismatch', f'{show(t)} cannot be looped over', v)
                    if v.kind == 'lend' or self.is_place(v) and isinstance(plain(self.place(v).type), Ref): lent = self.lend(p, True, v)
                    elif self.is_place(v): _, lent = self.use(v)
                    self.hidden(lent); item = gives.args[0]
                self.name(line.name, item, line.name_at, lent=lent if keeps(item) and t != Text else ())
            state['before'] = dict(self.moved)
        elif line.test: self.test(line.test)
        after = dict(self.moved); self.loops.append(state); t, _ = self.block(line.body, UNIT); self.loops.pop()
        if not isinstance(plain(t), Never): self.round(state)
        self.moved = after
        for b in state['breaks']: self.moved.update({k: v for k, v in b.items() if k.depth <= depth})
        self.pop()
        return line.kind == 'loop' and not line.test and not state['breaks']


# `else => value` in a definition follows the rule for arms, so the block has to know its value first.
def _block(self, node, want, scope=True, plain_block=Body.block):
    for line in node.lines:
        if line.kind == 'define' and line.otherwise: break
    else: return plain_block(self, node, want, scope)
    # Read as: the definition, with an arm in front that can only leave through its value.
    lines = []
    for line in node.lines:
        if line.kind == 'define' and line.otherwise: lines.append(Node('arm', line.otherwise.at, dict(test=Node('kind', line.at, dict(name='True')), value=line.otherwise)))
        lines.append(line)
    return plain_block(self, Node('block', node.at, dict(lines=lines)), want, scope)
Body.block = _block


CORE = None
CORE = File('core', syntax.parse(PRELUDE), None, None)
for d in CORE.kinds.values(): CORE.fill(d)


@contextmanager
def within(name):
    """A refusal in here is about this file."""
    try: yield
    except Refused as e: e.file = getattr(e, 'file', name); raise


def load(files, name='main', seen=None):
    """Reads and checks a file and everything it uses."""
    top = seen is None; seen = {} if top else seen
    if name not in seen:
        def used(path, at):
            key = '/'.join(path)
            if key not in files: raise Refused('use.unknown', f'there is no file {key}.sn', at)
            return load(files, key, seen)
        f = File.__new__(File); seen[name] = f; f.uses = {}; f.values = {}; f.kinds = {}; f.alternatives = {}
        with within(name): f.__init__(name, syntax.parse(files[name]), used, CORE)
    if top:
        for f in list(seen.values()):
            with within(f.name): f.check()
    return seen[name]
