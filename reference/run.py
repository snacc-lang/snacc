"""Runs a checked snacc program by walking it: the judge of what a program means. It trusts reference/check.py."""
import itertools, sys, threading
import check
from check import Refused
from walk import Runner, World, claims
from walk.built import HIGH, LOW
from walk.scope import Scope
from walk.system import System
from walk.values import Byte, Exit, Stop, at, show


TRIED = {'Int': [LOW, LOW + 1, -256, -3, -2, -1, 0, 1, 2, 3, 7, 8, 255, 1 << 32, HIGH - 1, HIGH], 'Byte': [Byte(n) for n in (0, 1, 2, 3, 127, 128, 254, 255)], 'Bool': [False, True]}
def disprove(home):
    """Refuses rules that a few hard values show to be wrong. Only the compiler proves the others."""
    def outcome(e, scope):
        try: return 'gives', at(Runner(World(), home).value(e, scope))
        except Stop as s: return 'stops', s.code
    for n in home.tree.items:
        if n.kind != 'rule': continue
        arm = n.body.lines[0]
        for values in itertools.product(*[TRIED[p.type.path[-1]] for p in n.params]):
            names = {p.name: v for p, v in zip(n.params, values)}; a, b = outcome(arm.test, Scope(None, dict(names))), outcome(arm.value, Scope(None, dict(names)))
            if a != b: raise Refused('rule.wrong', f'with {", ".join(f"{k} = {show(v)}" for k, v in names.items())} the left {a[0]} {show(a[1]) if a[0] == "gives" else a[1]} and the right {b[0]} {show(b[1]) if b[0] == "gives" else b[1]}', n.at)


def deep(work):
    """Run with a stack deep enough for recursive programs."""
    box = {}
    def go():
        try: box['value'] = work()
        except BaseException as e: box['error'] = e
    sys.setrecursionlimit(200_000); threading.stack_size(512 << 20)
    t = threading.Thread(target=go); t.start(); t.join()
    if 'error' in box: raise box['error']
    return box['value']


def main():
    from pathlib import Path
    path = Path(sys.argv[1]); files = {str(p.relative_to(path.parent).with_suffix('')): p.read_text() for p in path.parent.rglob('*.sn')}
    def go():
        if sys.argv[2:3] == ['tests']:
            out, code = claims.run(check.load(files, path.stem, every=True), files, ''.join(sys.argv[3:4]))
            sys.stdout.buffer.write(out); return code
        f = check.load(files, path.stem)
        with check.within(path.stem):
            disprove(f)
            if 'main' not in f.values: raise Refused('name.unknown', 'there is no main', (1, 1))
        s = System(sys.stdout.buffer.write, sys.stderr.buffer.write, sys.stdin.buffer.read, [a.encode() for a in sys.argv[2:]])
        return at(Runner(w := World(), f).call(w.of(f, 'main'), [('', s)]))
    try: code = deep(go)
    except Refused as e: sys.exit(f'{path.parent / e.file}.sn:{e}')
    except Exit as e: code = e.code
    except Stop as e: sys.stdout.flush(); sys.stderr.write(f'stopped: {e.text} [{e.code}]\n'); sys.exit(101)
    sys.stdout.flush(); sys.exit(code if isinstance(code, int) else 0)


if __name__ == '__main__': main()
