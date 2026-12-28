"""What happens in the operators and functions that nobody writes."""
from .values import *


LOW, HIGH, BITS = -(1 << 63), (1 << 63) - 1, (1 << 64) - 1


def wrap(n): n &= BITS; return n - (1 << 64) if n >> 63 else n
def fit(n, byte=False):
    if not (0 <= n < 256 if byte else LOW <= n <= HIGH): raise Stop('number.overflow', 'the result does not fit')
    return Byte(n) if byte else n
def divide(a, b):
    if b == 0: raise Stop('number.zero', 'division by zero')
    q = abs(a) // abs(b); return q if (a < 0) == (b < 0) else -q
def remainder(a, b):
    if b == 0: raise Stop('number.zero', 'division by zero')
    r = abs(a) % abs(b); return r if a >= 0 else -r
def shift(n):
    if not 0 <= n < 64: raise Stop('number.shift', 'a shift goes from 0 to 63')
    return n
def halt(t): raise Stop('stop', t.decode(errors='replace'))
def leave(n): raise Exit(n & 255)
def replace(place, new): old = at(place); place.set(new); return old
PROVIDED = {'exit': leave, 'stop': halt, 'replace!': replace}

def settled(v):
    """A value as Python can hash it: what a reference leads to counts, like for `==`."""
    v = at(v)
    if isinstance(v, Shared): return settled(v.value)
    if isinstance(v, Kind): return (v.name, *map(settled, v.values))
    if isinstance(v, Group): return tuple(map(settled, v.values))
    return tuple(map(settled, v)) if isinstance(v, list) else v
ARITHMETIC = {'+': lambda a, b: a + b, '-': lambda a, b: a - b, '*': lambda a, b: a * b, '/': divide, '%': remainder}
COMPARE = {'<': lambda a, b: a < b, '<=': lambda a, b: a <= b, '>': lambda a, b: a > b, '>=': lambda a, b: a >= b}
WORDS = {'both': lambda a, b: a & b, 'either': lambda a, b: a | b, 'differ': lambda a, b: a ^ b, 'flip': lambda a: ~a,
         'shift_left': lambda a, b: wrap(a << shift(b)), 'shift_right': lambda a, b: wrap((a & BITS) >> shift(b)),
         'add': lambda a, b: wrap(a + b), 'subtract': lambda a, b: wrap(a - b), 'multiply': lambda a, b: wrap(a * b), 'hash': lambda v: wrap(hash(settled(v))), 'which': lambda v: [*v.decl.kinds].index(v.name)}


OUTSIDE = 'this is not inside the list or text'    # as core says it
def item(xs, i):
    if not 0 <= i < len(xs): raise Stop('list.outside', OUTSIDE)
    return Byte(xs[i]) if isinstance(xs, bytes) else xs[i]
def part(t, a, b):
    if not 0 <= a <= b <= len(t): raise Stop('list.outside', OUTSIDE)
    return t[a:b]
def copy(v):
    if isinstance(v, list): return [copy(x) for x in v]
    if isinstance(v, Group): return Group(v.names, [copy(x) for x in v.values])
    if isinstance(v, Kind): return Kind(v.name, v.decl, [copy(x) for x in v.values], v.names)
    return v
def text(v): return v if isinstance(v, bytes) else bytes(v) if isinstance(v, list) else str(v if isinstance(v, bool) else int(v)).encode()
def push(c, x): c.get().append(x); return UNIT
def pop(c): xs = c.get(); return some(xs.pop()) if xs else NONE
get = lambda xs, i: some(item(xs, i)) if 0 <= i < len(xs) else NONE
def swap(xs, i, j): xs[i], xs[j] = item(xs, j), item(xs, i); return UNIT
BUILT = {'swap!': swap, 'text': text, 'byte': lambda n: some(Byte(n)) if 0 <= n < 256 else NONE, 'int': int, 'less': lambda a, b: a < b, 'size': len, 'get': get, 'part': part, 'bytes': lambda t: [Byte(b) for b in t]}
