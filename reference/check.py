"""Decides whether a program is snacc: names, types, complete choices, moves and references, as docs/spec says."""
import posixpath
from contextlib import contextmanager
import syntax
from parse.tree import Node, Refused
from body import Body
from growth import Graph
from body.built import OPERATORS, built
from kinds import *

PRELUDE = '''
Bool = True | False
Option(T) = Some(T) | None
Result(T, E) = Ok(T) | Err(E)
Ordered = interface { less: (&self, &Self) -> Bool }
Show = interface { text: (&self) -> Text }
Equal = interface { }
Alternatives = interface { }
Fault = (path: Text, _number: Int) {
    is_missing = (&self) -> Bool { self._number == 2 }
    is_denied = (&self) -> Bool { self._number == 1 or self._number == 13 }
    text = (&self) -> Text { "{self.path}: {self.why()}" }
    why = (&self) -> Text {
        self._number is {
            1 | 13 => "this is not allowed"
            2 => "there is no such file"
            20 => "a part of this path is not a folder"
            21 => "this is a folder"
            17 => "this is there already"
            8 => "this is not a program for this machine"
            22 => "this cannot be a path"
            26 => "a program is running from this file"
            39 => "there is something in this folder"
            28 => "there is no room left"
            n => "the system answers with {n}"
        }
    }
}
'''


class File:
    def __init__(self, name, tree, load, core):
        self.name, self.tree, self.core = name, tree, core
        self.kinds, self.alternatives, self.values, self.types, self.busy, self.uses, self.owners = {}, {}, {}, {}, set(), {}, {}; self.pending, self.checked = [], set(); self.adds, self.added, self.blocks = [], {}, []
        for n in tree.items:
            if n.kind == 'use': self.once(n.path[-1], n.at); self.uses[n.path[-1]] = load(n.path, n.at)
            elif n.kind == 'adds': self.adds.append(n)
            elif n.kind == 'named': self.once(n.name, n.at); self.values[n.name] = n
            elif n.kind in ('kind_of', 'interface'):
                self.once(n.name, n.at); self.kinds[n.name] = Decl(n.name, [], self, n, ready=False)
                if n.kind == 'kind_of' and n.type.kind == 'either':
                    for k in n.type.kinds: self.once(k.path[0], k.at); self.alternatives[k.path[0]] = self.kinds[n.name]
        titles = set()
        for n in tree.items:
            if n.kind != 'test': continue
            if n.name in titles: raise Refused('name.twice', 'this file has a test of this name already', n.named_at)
            titles.add(n.name)

    def once(self, name, at):
        if name in self.uses or name in self.values or name in self.kinds or name in self.alternatives or self.core and (self.core.kind(name) or self.core.owner(name) or name == 'bits' or name in PROVIDED):
            raise Refused('name.twice', f'{name} is already defined', at)

    BUILT = {d.name: d for d in (INT, BYTE, TEXT, LIST, SHARED, SYSTEM, NOWHERE)}
    def kind(self, name): return self.kinds.get(name) or (self.core.kind(name) if self.core else self.BUILT.get(name))
    def owner(self, name):
        d = self.alternatives.get(name) or (self.core.owner(name) if self.core else None)
        if d: self.fill(d); return d
        d = self.kind(name)
        if d: self.fill(d); d = d.members['='].decl if d.shape == 'alias' else d
        if d and d.home: d.home.fill(d)
        return d if d and d.shape == 'record' else None

    # Reading types.
    def gives(self, n, of=None, self_type=None):
        """The type that a function gives. Only this can be `Never`, since there is no value of it."""
        if n.kind == 'named_type' and len(n.path) == 1 and n.items is None and self.kind(n.path[0]) is NOWHERE: return NEVER
        return self.type(n, of, self_type)
    def type(self, n, of=None, self_type=None, bare=False):
        """`bare` also takes an interface, and a type whose parameters are left open: what a second name and `any` need."""
        go = lambda x: self.type(x, of, self_type); k = n.kind; of = of or {}
        def part(x):
            t = go(x)
            if isinstance(t, Ref) and t.var: raise Refused('loan.inside', 'a &var stands alone: it cannot be a part, an item or a T', x.at)
            return t
        if k == 'ref': 
            return Ref(n.var, part(n.of))
        if k == 'group_type':
            names = tuple(x or '' for x, _ in n.items)
            if any(names) and not all(names): raise Refused('group.order', 'name all parts of a group or none', n.at)
            if len(set(names)) != len(names) and any(names): raise Refused('group.twice', 'a name is given twice', n.at)
            return Group(names if any(names) else (), tuple(part(x) for _, x in n.items))
        if k == 'arrow': return Fun(tuple(map(go, n.params)), self.gives(n.gives, of, self_type))
        if k == 'any_type':
            return self.face(n.of, of, self_type)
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
        if d is NOWHERE: raise Refused('grammar.type', 'Never is only what a function gives: there is no value of it', n.at)
        args = tuple(part(x) for _, x in n.items or [])
        self.fill(d, shallow=True)
        count = len(d.of)
        if len(args) != count and not (bare and not args and n.items is None): raise Refused('type.count', f'{name} needs {count} type parameters', n.at)
        if d.shape == 'alias': d, args = d.members['='].decl, args or d.members['='].args
        if d.shape == 'interface' and not bare: raise Refused('type.mismatch', f'{name} is an interface; write any {name}', n.at)
        return Named(d, args)

    def wish(self, body, d, by, at):
        """What a type asks of its type parameters, asked where a value of it is made."""
        for name, bounds in d.node.of:
            for x in bounds: body.later(by[name], self.face(x, by), at)
    def face(self, n, of, self_type=None):
        """An interface with what it is asked for, as `any` of it."""
        t = self.type(n, of, self_type, bare=True)
        if not isinstance(t, Named) or t.decl.shape != 'interface': raise Refused('type.mismatch', 'this is not an interface', n.at)
        if len(t.args) != len(t.decl.of): raise Refused('type.count', f'{t.decl.name} needs {len(t.decl.of)} type parameters', n.at)
        return Any(t.decl, t.args)
    def bounds(self, of, at, known={}, holding=()):
        """Type parameters as types. A bound knows those that stand before it."""
        out = {}
        for name, bounds in of:
            if name in out or self.kind(name) or self.owner(name): raise Refused('name.twice', f'{name} is already defined', at)
            out[name] = Rigid(name, tuple(self.face(x, {**known, **out}) for x in bounds), name in holding)
        return out

    def fill(self, d, shallow=False):
        """Work out what a named type holds and does, once."""
        if d.ready or d.home is not self and d.home.fill(d, shallow) is None: return
        n = d.node
        if d.shape == 'plain':
            d.of = [(x, ()) for x, _ in n.of]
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
                own = Rigid('Self')
                d.members[m.name] = Member(how, ('',) * (len(m.type.params) - 1), Fun(tuple(self.type(x, of, own) for x in m.type.params[1:]), self.gives(m.type.gives, of, own)))
            else:
                if m.value.kind != 'function': raise Refused('grammar.file', 'a type holds only functions', m.at)
                d.members[m.name] = self.member(m, of, me, d)

    def mark(self, name, changes, at):
        if name.endswith('!') != changes: raise Refused('name.mark', 'a name ends in ! exactly when its first parameter is a &var', at)

    def member(self, m, of, me, block):
        own = self.bounds(m.of, m.at, of)
        for n in own:
            if n in of: raise Refused('name.twice', f'{n} is already a type parameter of the type', m.at)
        of = {**of, **own}; ps = m.value.params
        mine = bool(ps) and ps[0].type is None
        t = self.signature(m.value, of, me)
        first = t.params[0] if t.params else None
        self.mark(m.name, isinstance(first, Ref) and first.var, m.at)
        return Member(ps[0].how if mine else None, tuple(p.name for p in ps[mine:]), Fun(t.params[mine:], t.gives), tuple(own), m, block)

    def signature(self, f, of, me=None):
        def one(i, p):
            if p.type: return self.type(p.type, of, me)
            if i or not me: raise Refused('name.unknown', 'self stands first, in a function of a type', p.at)
            return me if not p.how else Ref(p.how == '&var', me)
        return Fun(tuple(one(i, p) for i, p in enumerate(f.params)), self.gives(f.gives, of, me) if f.gives else UNIT)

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

    def again(self, home, node, decl, holding, at):
        """`node` of `home` is used here with references in these type parameters, so it has to be right for that too."""
        if holding: self.pending.append((home, node, decl, holding, at))
    def check_again(self):
        """Whether there was something to check. A function is checked once for each choice of parameters that hold references."""
        todo, self.pending = self.pending, []
        for home, node, decl, holding, at in todo:
            if (id(node), holding) in home.checked: continue
            home.checked.add((id(node), holding)); before = home.pending; home.pending = []; kept = [(n, dict(n.parts)) for n in nodes(node)]
            of = home.bounds(decl.node.of, decl.node.at, {}, holding) if decl else {}; of = {**of, **home.bounds(node.of, node.at, of, holding)}
            me = whole(decl, of) if decl else None
            try: Body(home, of, me).function(node.value, home.signature(node.value, of, me), node.at)
            except Refused as e:
                many = ' and '.join(sorted(holding)); raise Refused(e.code, f'{node.name} cannot be used with a reference in {many}: {e.text}, at {home.name}.sn:{e.at[0]}:{e.at[1]}', at) from None
            finally:
                for n, parts in kept: n.parts.clear(); n.parts.update(parts)
            # What it uses in turn is still about this place.
            self.pending += [(*x[:4], at) for x in home.pending]; home.pending = before
        return bool(todo)

    def find_blocks(self):
        """Finds out which type each block of functions is for."""
        for n in self.adds:
            for x, _ in n.of:
                if self.kind(x): raise Refused('name.twice', f'{x} is a type, and here stands a name for any type', n.at)
            t = self.type(Node('named_type', n.at, dict(path=n.path, items=None)), bare=True); d = t.decl
            if d.shape == 'interface': raise Refused('grammar.type', f'{d.name} is an interface', n.at)
            if len(n.of) != (0 if t.args else len(d.of)): raise Refused('type.count', f'{d.name} has other type parameters', n.at)
            of = self.bounds(n.of, n.at); self.blocks.append((Block(d, n, [(x, ()) for x in of], t if t.args else Named(d, tuple(of.values())), self), of))
    def add(self, own):
        """Reads the blocks for the types of this file, or those for others. A type has the first for everybody, the others are for whoever uses this file."""
        for block, of in self.blocks:
            d = block.decl
            if (d.home is self) != own: continue
            for m in block.node.members:
                if m.value.kind != 'function': raise Refused('grammar.file', 'a type holds only functions', m.at)
                # Two files can each keep a function of the same name for themselves.
                there = (own or m.name[0] != '_') and (m.name in d.members or d.shape == 'record' and d.kinds and m.name in d.kinds[d.name][0]) or not d.home and built(CORE, Named(d, (Byte,) * len(d.of)), m.name) or (d, m.name) in self.added
                if there: raise Refused('name.twice', f'{d.name} already has a {m.name}', m.at)
                got = self.member(m, of, block.me, block)
                if own: d.members[m.name] = got
                else: self.added[d, m.name] = got

    def declare(self):
        for d in self.kinds.values(): self.fill(d); self.bounds(d.node.of, d.node.at)

    def function(self, graph, node, decl, of, me, t, at):
        body = Body(self, of, me); body.function(node.value, t, at)
        graph.body(self.name, node, decl, of, body.used)

    def check(self, graph):
        for name, n in self.values.items():
            self.value(name, n.at)
            if n.value.kind == 'function': self.function(graph, n, None, self.bounds(n.of, n.at), None, self.types[name][0], n.value.at)
        for d in self.kinds.values():
            if d.node.kind != 'kind_of' or d.shape == 'alias': continue
            of = self.bounds(d.node.of, d.node.at); me = Named(d, tuple(of.values()))
            for m in d.node.members:
                own = {**of, **self.bounds(m.of, m.at, of)}
                self.function(graph, m, d, own, me, self.signature(m.value, own, me), m.at)
        for block, of in self.blocks:
            for m in block.node.members:
                own = {**of, **self.bounds(m.of, m.at, of)}
                self.function(graph, m, block, own, block.me, self.signature(m.value, own, block.me), m.at)
        # A test is checked like a block of its file that nothing calls.
        for n in self.tree.items:
            if n.kind != 'test': continue
            b = Body(self, {}); b.push(); b.block(n.body, UNIT); b.pop(); b.finish()


CORE = None
CORE = File('core', syntax.parse(PRELUDE), None, None)
for d in CORE.kinds.values(): CORE.fill(d)
FAULT = CORE.kinds['Fault']


@contextmanager
def within(name):
    """A refusal in here is about this file."""
    try: yield
    except Refused as e: e.file = getattr(e, 'file', name); raise


def nodes(n):
    """A node and everything below it, as it was read."""
    if isinstance(n, Node):
        yield n
        for k, v in n.parts.items():
            if k not in ('decl', 'made', 'names', 'real'): yield from nodes(v)
    elif isinstance(n, (list, tuple)):
        for x in n: yield from nodes(x)
def again(f):
    with within(f.name): return f.check_again()


def held(name, files):
    """Reads a file, with what other files hold in the place of `use "path"`."""
    with within(name):
        tree = syntax.parse(files[name])
        for n in nodes(tree):
            if n.kind != 'content': continue
            path = posixpath.normpath(posixpath.join(posixpath.dirname(name), n.path)); key = path if path in files else path.removesuffix('.sn')
            if key not in files or key == path and not '.' in path or path.startswith(('/', '..')): raise Refused('use.unknown', f'there is no file {n.path}', n.path_at)
            n.kind = 'text'; n.parts['value'] = [files[key].encode()]
    return tree
def load(files, name='main', seen=None, every=False):
    """Reads and checks a file and everything it uses. With `every`, all files are read and given by name, as their tests are run."""
    top = seen is None; seen = {} if top else seen
    if name not in seen:
        def used(path, at):
            key = '/'.join(path)
            if key not in files: raise Refused('use.unknown', f'there is no file {key}.sn', at)
            return load(files, key, seen)
        tree = held(name, files)
        f = File.__new__(File); seen[name] = f; f.uses = {}; f.values = {}; f.kinds = {}; f.alternatives = {}; f.added = {}
        with within(name): f.__init__(name, tree, used, CORE)
    if top:
        if every:
            for other in files:
                if '.' not in other: load(files, other, seen)
        graph = Graph()
        for f in list(seen.values()):
            with within(f.name): f.declare(); f.find_blocks()
        for own in (True, False):
            for f in seen.values():
                with within(f.name): f.add(own)
        # Before anything walks into a type.
        for f in seen.values(): graph.declared(f.name, f.kinds.values())
        graph.refuse()
        for f in list(seen.values()):
            with within(f.name): f.check(graph)
        graph.refuse()
        while any([again(f) for f in seen.values()]): pass
    return seen if every else seen[name]
