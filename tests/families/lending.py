"""Values used while they are lent, and after they are given away."""
import itertools
from suite import Case


def lending():
    """Using a value while a reference to it, or to a part of it, is alive."""
    lent = {'x.a': ('a',), 'x.b': ('b',), 'x': ()}
    uses = {'reads': ('_ = {p} == {p}', 'read'), 'changes': ('{p} = {v}', 'change'), 'reads by reference': ('look{t}(&{p})', 'read'), 'changes by reference': ('touch{t}(&var {p})', 'change')}
    types = 'P := (n: int)\nX := (a: P, b: P)\nlook_p := (p: &P) { }\ntouch_p := (p: &var P) { }\nlook_x := (x: &X) { }\ntouch_x := (x: &var X) { }\n'
    for (what, path), var, (use, (line, how)), (other, opath), after in itertools.product(lent.items(), (False, True), uses.items(), lent.items(), (False, True)):
        whole_ = other == 'x'; value = 'X(P(1), P(2))' if whole_ else 'P(9)'
        meets = path[:len(opath)] == opath[:len(path)]; bad = meets and (var or how == 'change') and not after
        ref = f'r := {"&var " if var else "&"}{what}'; act = line.format(p=other, v=value, t='_x' if whole_ else '_p')
        # `after`: the reference is held by an inner block that has ended.
        body = f'{{ {ref}, () }}\n    {act} // here' if after else f'{ref}\n    {act} // here'
        c = Case(f'{use} {other} while {"&var " if var else "&"}{what} is {"gone" if after else "held"}', {'main': types + f'f := () -> int {{\n    var x := X(P(1), P(2))\n    {body}\n    0\n}}'}, where='lending')
        if bad: c.refused, c.line = 'borrow.busy', 10
        else: c.asks = [('f()', '=', '0')]
        yield c


def moving():
    """A list used after each way of giving it away or lending it."""
    take = {'a definition': 'b := {x}', 'a change': 'other = {x}', 'an argument': '_ = eat({x})', 'a list': 'b := [{x}]', 'a group': 'b := ({x}, 1)', 'a type': 'b := Box({x})', 'taking apart': '(p, q) := ({x}, 1)'}
    keep = {'copying': 'b := {x}.copy()', 'lending': '_ = size(&{x})', 'a call with a dot': '_ = {x}.len()', 'comparing': '_ = {x} == {x}', 'looping': 'for i in {x} { _ = i }'}
    shapes = {'': '{0}', 'in an if': 'if yes {{ {0} }}', 'in both branches': 'if yes {{ {0} }} else {{ {0} }}', 'in a loop': 'for i in 0..2 {{ _ = i, {0} }}', 'then leaving': 'if yes {{ {0}, return 5 }}', 'then a new value': '{0}\n    x = [4]'}
    pre = 'Box := (items: List(int))\neat := (x: List(int)) -> int { x.len() }\nsize := (x: &List(int)) -> int { x.len() }\n'
    for (n, act), (s, shape) in itertools.product({**take, **keep}.items(), shapes.items()):
        gone = n in take; act = act.replace('{x}', 'x').replace('i in', 'j in').replace('_ = i', '_ = j') if n == 'looping' else act.replace('{x}', 'x')
        src = pre + f'f := (yes: bool) -> int {{\n    var x := [1, 2]\n    var other := [0]\n    other.push!(1)\n    {shape.format(act)}\n    x.len()\n}}'
        c = Case(f'{n} {s}'.strip(), {'main': src}, where='moving'); size = 1 if s == 'then a new value' else 2
        if gone and s not in ('then leaving', 'then a new value'): c.refused = 'move.used'
        else: c.asks = [('f(False)', '=', str(size)), ('f(True)', '=', '5' if s == 'then leaving' else str(size))]
        yield c
