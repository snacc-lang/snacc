"""The functions that nobody writes: those of the types that core provides, and of bits."""
from kinds import *


def built(core, t, name):
    """Functions of the types that core provides."""
    d = t.decl; m = lambda how, names, params, gives: Member(how, names, Fun(params, gives))
    BOOL = core.kind('Bool'); option = lambda x: Named(core.kind('Option'), (x,)); less = m('&', ('other',), (Ref(False, t),), Named(BOOL))
    may = lambda x: Named(core.kind('Result'), (x, Named(core.kind('Fault'))))
    if d in (INT, BYTE, TEXT) and name in ('text', 'less'): return less if name == 'less' else m('&', (), (), Text)
    if d is BOOL and name == 'text': return m('&', (), (), Text)
    if d is INT and name == 'byte': return m('&', (), (), option(Byte))
    if d is BYTE and name == 'int': return m('&', (), (), Int)
    if d in (TEXT, LIST) and name == 'size': return m('&', (), (), Int)
    if d is TEXT: return {'get': m('&', ('at',), (Int,), option(Byte)), 'part': m('&', ('from', 'to'), (Int, Int), Text), 'bytes': m('&', (), (), Named(LIST, (Byte,)))}.get(name)
    if d is LIST:
        x = t.args[0]
        if name == 'text' and isinstance(plain(x), Var): plain(x).link = Byte    # calling it says what the type is
        if name == 'text' and plain(x) == Byte: return m('&', (), (), Text)
        return {'get': m('&', ('at',), (Int,), option(Ref(False, x) if moves(x) else x)), 'push!': m('&var', ('item',), (x,), UNIT), 'pop!': m('&var', (), (), option(x)), 'swap!': m('&var', ('one', 'other'), (Int, Int), UNIT), 'pushed': m('', ('item',), (x,), t)}.get(name)
    if d is SHARED: x = t.args[0]; return m('&', (), (), Ref(False, x)) if name == 'value' else None
    if d is OUTPUT: return {'print': m('&', ('text',), (Text,), UNIT), 'write': m('&', ('bytes',), (Ref(False, Named(LIST, (Byte,))),), UNIT), 'is_terminal': m('&', (), (), Named(BOOL))}.get(name)
    if d is SYSTEM: return {'arguments': m('&', (), (), Named(LIST, (Text,))), 'clock': m('&', (), (), Int), 'environment': m('&', ('name',), (Text,), option(Text)),
                              'run': m('&', ('path', 'arguments'), (Text, Ref(False, Named(LIST, (Text,)))), may(Int))}.get(name)
    if d is FILES:
        path = ('path',); bytes_ = Named(LIST, (Byte,))
        return {'read': m('&', path, (Text,), may(bytes_)), 'write': m('&', ('path', 'bytes'), (Text, Ref(False, bytes_)), may(UNIT)),
                'list': m('&', path, (Text,), may(Named(LIST, (Group(('name', 'folder'), (Text, Named(BOOL))),)))), 'make_folder': m('&', path, (Text,), may(UNIT)), 'hold': m('&', ('bytes',), (Ref(False, Named(LIST, (Byte,))),), may(Text)), 'move': m('&', ('path', 'to'), (Text, Text), may(UNIT)), 'remove': m('&', path, (Text,), may(UNIT)), 'here': m('&', (), (), may(Text)), 'allow_running': m('&', path, (Text,), may(UNIT))}.get(name)
    if d is INPUT: return {'read': m('&', (), (), Named(LIST, (Byte,)))}.get(name)

OPERATORS = {'+': 'add', '-': 'subtract', '*': 'multiply', '/': 'divide', '%': 'remainder'}
two = Fun((Int, Int), Int)
BITS = {**{n: two for n in ('both', 'either', 'differ', 'shift_left', 'shift_right', 'add', 'subtract', 'multiply')}, 'flip': Fun((Int,), Int), 'hash': None, 'which': None}
