"""Leaving loops and functions."""
import itertools
from suite import Case


def leaving():
    """Every way to leave, from every depth: what still runs is counted."""
    inner = {'arm return': 'x == {k} => return log + 1000', 'if return': 'if x == {k} {{ return log + 1000 }}', 'arm break': 'x == {k} => break', 'if break': 'if x == {k} {{ break }}',
             'arm continue': 'x == {k} => continue', 'if continue': 'if x == {k} {{ continue }}', 'choice break': 'x is {{ {k} => break, _ => () }}', 'choice continue': 'x is {{ {k} => continue, _ => () }}',
             'choice return': 'x is {{ {k} => return log + 1000, _ => () }}', 'else break': 'if x != {k} {{ }} else {{ break }}', 'block continue': '{{ x == {k} => continue }}', 'nothing': 'if x == {k} {{ }}'}
    heads = {'range': 'for x in 0..5', 'list': 'for x in [0, 1, 2, 3, 4]', 'condition': 'var i := -1\n    while i < 4', 'forever': 'var i := -1\n    while True'}
    for (h, head), (n, line), k in itertools.product(heads.items(), inner.items(), range(-1, 6)):
        start = {'condition': 'i = i + 1\n        x := i', 'forever': 'i >= 4 => break\n        i = i + 1\n        x := i'}.get(h, '')
        log = 0; out = None
        for x in range(5):
            log += 1
            if x == k:
                if 'return' in n: out = log + 1000; break
                if 'break' in n: break
                if 'continue' in n: continue
            log += 10
        src = f'f := () -> int {{\n    var log := 0\n    {head} {{\n        {start}\n        log = log + 1\n        {line.format(k=k)}\n        log = log + 10\n    }}\n    log\n}}'
        yield Case(f'{n} at {k} in a {h} loop', {'main': src}, [('f()', '=', str(out if out is not None else log))], where='leaving')
