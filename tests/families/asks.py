"""What the families share: edge values, school arithmetic, and questions cut into cases."""
from suite import Case


LOW, HIGH = -(1 << 63), (1 << 63) - 1
SOME = [LOW, LOW + 1, -(1 << 32), -256, -7, -2, -1, 0, 1, 2, 3, 10, 255, 1 << 31, (1 << 62), HIGH - 1, HIGH]


def whole(op, a, b):
    """School arithmetic with the fraction dropped, or the code it stops with."""
    if op in '/%' and b == 0: return 'number.zero'
    if op in '/%':
        q = 0; x, y = abs(a), abs(b); q = x // y; r = x - q * y
        return (q if (a >= 0) == (b > 0) else -q) if op == '/' else (r if a >= 0 else -r)
    return {'+': a + b, '-': a - b, '*': a * b}[op]
def ask(e, v, low=LOW, high=HIGH):
    if isinstance(v, str): return e, 'panics', v
    return (e, '=', str(v)) if low <= v <= high else (e, 'panics', 'number.overflow')
def batches(where, name, asks, files='', size=60):
    for i in range(0, len(asks), size): yield Case(f'{name} {i // size}', {'main': files}, asks[i:i + size], where=where)
