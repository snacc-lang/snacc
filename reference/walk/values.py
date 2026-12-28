"""What a running program holds, and the ways it stops or jumps."""
from dataclasses import dataclass, field
import check


class Stop(Exception):
    def __init__(self, code, text=''): super().__init__(f'{code}: {text}'); self.code, self.text = code, text
class Exit(Exception):
    def __init__(self, code): self.code = code
class Return(Exception):
    def __init__(self, value): self.value = value
class Break(Exception): pass
class Continue(Exception): pass


class Byte(int): pass
@dataclass
class Group: names: tuple; values: list
@dataclass
class Kind:
    name: str; decl: object; values: list = field(default_factory=list); names: tuple = ()
    def __eq__(self, o): return self.name == o.name and self.values == o.values
@dataclass
class Shared: value: object
@dataclass
class Function: node: object; home: object; around: object = None
class Cell:
    """What a &var points at."""
    def __init__(self, get, set): self.get, self.set = get, set
    def __eq__(self, o): return self.get() == at(o)


def at(v):
    while isinstance(v, Cell): v = v.get()
    return v
def cell(v): return v.get() if isinstance(v, Cell) else v


UNIT = Group((), [])
OPTION, RESULT = check.CORE.kinds['Option'], check.CORE.kinds['Result']
ok, err = (lambda v: Kind('Ok', RESULT, [v], ('',))), (lambda path, number: Kind('Err', RESULT, [Kind('Fault', check.FAULT, [path, number], ('path', '_number'))], ('',)))
NONE, some = Kind('None', OPTION), lambda v: Kind('Some', OPTION, [v], ('',))


def show(v):
    """A value as it would be written, for reports."""
    v = at(v); many = lambda names, vs: '(' + ', '.join((n + ' = ' if n else '') + show(x) for n, x in zip(names or [''] * len(vs), vs)) + ')'
    if isinstance(v, Shared): return show(v.value)
    if isinstance(v, bytes): return '"' + v.decode(errors='backslashreplace').replace('\n', '\\n') + '"'
    if isinstance(v, list): return '[' + ', '.join(map(show, v)) + ']'
    if isinstance(v, Group): return many(v.names, v.values)
    if isinstance(v, Kind): return v.name + (many(v.names, v.values) if v.values else '')
    return str(v if isinstance(v, bool) else int(v)) if isinstance(v, int) else f'<{type(v).__name__}>'
