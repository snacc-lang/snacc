"""Runs the snacc suite. Cases are described in tests/README.md. The judge is reference/ until the compiler can take over."""
import contextlib, os, re, resource, sys, tempfile, time
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass, field
from pathlib import Path
ROOT = Path(__file__).parent.parent; sys.path.insert(0, str(ROOT / 'reference'))
sys.path.insert(0, str(ROOT / 'tests'))
import check, run, native
COMPILER = os.environ.get('SNACC')     # a compiled compiler to judge instead of reference/
from check import Refused
STEPS = 300_000
# The whole suite stays under 8 GB, whatever a program does: this many processes with this much each. $WORKERS is for machines with more.
WORKERS, MEMORY = int(os.environ.get('WORKERS') or min(8, os.cpu_count() or 1)), 1 << 30
def limited(): resource.setrlimit(resource.RLIMIT_AS, (MEMORY, MEMORY))


@dataclass
class Case:
    name: str; files: dict; asks: list = field(default_factory=list)    # (expression, '=' or 'stops', answer)
    refused: str = ''; line: int = 0; column: int = 0; prints: bytes = None; where: str = ''; code: int = 0; given: tuple = (); asked: tuple = ()


def read(path):
    """Cases of one file."""
    out = []
    for n, chunk in enumerate(re.split(r'^=== ', path.read_text(), flags=re.M)[1:]):
        name, body = chunk.split('\n', 1); c = Case(name.strip(), {}, where=f'{path.stem}'); current, text, lines = 'main', [], body.split('\n'); i = 0
        while i < len(lines):
            l = lines[i]
            if l.startswith('--- '): c.files[current] = '\n'.join(text); current, text = l[4:].strip().removesuffix('.sn'), []
            elif l.startswith('>> '):
                i += 1; kind, _, answer = lines[i].partition(' ')
                if kind not in ('=', 'stops'): raise ValueError(f'{path}: {name}: {lines[i]!r} is not an answer')
                c.asks.append((l[3:], kind, answer))
            elif l.startswith('refused '): c.refused, _, column = l[8:].strip().partition(' at '); c.column = int(column or 0)
            elif l.startswith('exits '): c.code = int(l[6:])
            elif l.startswith('given '): c.given = tuple(l[6:].split())
            elif l.strip() == 'prints' or l.startswith('asked '):
                c.asked = tuple(l[6:].split()) if l.startswith('asked ') else ()
                c.prints = '\n'.join(lines[i + 1:]).strip('\n').encode() + b'\n'; break
            else: text.append(l)
            i += 1
        c.files[current] = '\n'.join(text); c.files.setdefault('main', '')
        for t in c.files.values():
            for k, l in enumerate(t.split('\n'), 1):
                if l.endswith('// here'): c.line = k
        if not (c.asks or c.refused or c.prints is not None): raise ValueError(f'{path}: {name}: nothing is asked')
        out.append(c)
    return out


def judge(c):
    """None when the case holds, else what went wrong."""
    if COMPILER: return native.judge(COMPILER, c)
    files = dict(c.files)
    files['main'] += ''.join(f'\nask_{i} = () -> Bool {{ ({e}) == ({a}) }}' if k == '=' else f'\nask_{i} = () {{ _ = {e} }}' for i, (e, k, a) in enumerate(c.asks))
    try: f = check.load(files); run.disprove(f)
    except Refused as e:
        if c.refused != e.code: return f'refused: {e}'
        if c.line and e.at[0] != c.line: return f'refused at line {e.at[0]}, not {c.line}: {e}'
        return f'refused at column {e.at[1]}, not {c.column}: {e}' if c.column and e.at[1] != c.column else None
    if c.refused: return f'accepted, but should be refused with {c.refused}'
    def one(name, args=()): w = run.World(STEPS); return run.at(run.Runner(w, f).call(w.of(f, name), [('', a) for a in args]))
    for i, (e, k, a) in enumerate(c.asks):
        try: got = one(f'ask_{i}')
        except run.Stop as s:
            if k != 'stops' or s.code != a: return f'{e}: stops with {s}'
            continue
        if k == 'stops': return f'{e}: does not stop, should with {a}'
        if got is not True: return f'{e}: is not {a}'
    if c.prints is not None and not c.asked:
        out = []
        try:
            with tempfile.TemporaryDirectory(dir='/dev/shm') as t, contextlib.chdir(t): code = one('main', [run.System(out.append, out.append, lambda: b'', [a.encode() for a in c.given])])
        except run.Exit as e: code = e.code
        except run.Stop as s: return f'main stops with {s}'
        if b''.join(out) != c.prints: return f'prints {b"".join(out)!r}, not {c.prints!r}'
        if (code if isinstance(code, int) else 0) != c.code: return f'exits with {code}, not {c.code}'


def examples():
    """Every example of the spec, as a file or as lines of a function. Those marked `parts` need files that are not shown, so they are only read. One marked `refused` is something the compiler says."""
    bad, count, said = [], 0, (ROOT / 'tests/suite/said.txt').read_text()
    for path in sorted((ROOT / 'docs/spec').glob('*.md')):
        text = path.read_text()
        for m in re.finditer(r'^```(\w*)\n(.*?)^```', text, re.S | re.M):
            if m[1] == 'grammar': continue
            if m[1] == 'refused':
                count += 1
                if m[2] not in said: bad.append(f'spec: {path.name}: the compiler never says this: {m[2]}')
                continue
            count += 1; errors = []
            for source in (m[2], 'example = (system: System, source: Text) {\n' + m[2] + '\n}'):
                try: check.syntax.parse(source) if m[1] == 'parts' else check.load({'main': source}); break
                except Refused as e: errors.append(str(e))
            else: bad.append(f'spec: {path.name}:{text[:m.start()].count(chr(10)) + 1}: ' + ', or in a function: '.join(errors))
    return bad, count, count
def group(cases):
    """Judges cases: what went wrong, how many programs, how many checks."""
    def go():
        bad, programs, checks = [], 0, 0
        for c in cases:
            programs += 1; checks += max(1, len(c.asks))
            try: wrong = judge(c)
            except Exception as e:
                import traceback; wrong = 'the judge itself failed: ' + ' | '.join(traceback.format_exception_only(e))[:300] + ' at ' + ' < '.join(f'{f.name}:{f.lineno}' for f in traceback.extract_tb(e.__traceback__)[-1:-5:-1])
            if wrong: bad.append(f'{c.where}: {c.name}: {wrong}')
        return bad, programs, checks
    return run.deep(go)
def chosen(cases, pick): return [c for c in cases if pick in f'{c.where}: {c.name}']
def piece(i, pick):
    import generated; make, args = generated.PIECES[i]; return group(chosen(make(*args), pick))


def main():
    began = time.time(); import generated
    pick = sys.argv[1] if len(sys.argv) > 1 else ''
    written = [c for p in sorted((ROOT / 'tests/suite').glob('*.test')) for c in read(p)]; pieces = range(len(generated.PIECES))
    if pick == '--one':
        # One process, stopping at the first wrong case, with one piece of the random programs: for tests/sabotage.py, which runs many of these at once.
        few = [i for i in pieces if generated.PIECES[i][0] is not generated.programs] + [pieces[-1]]
        sys.exit(any(group([c])[0] for c in written) or examples()[0] or any(piece(i, '')[0] for i in few))
    with ProcessPoolExecutor(WORKERS, initializer=limited) as pool:
        jobs = [pool.submit(examples), pool.submit(group, chosen(written, pick)), *(pool.submit(piece, i, pick) for i in pieces)]; jobs += [pool.submit(native.whole, COMPILER), pool.submit(native.wordings, COMPILER, written)] if COMPILER else []; done = [j.result() for j in jobs]
    bad = [b for d in done for b in d[0]]
    # Every code the spec lists needs a case, and no case may use a code the spec does not list.
    listed = set(re.findall(r'^\| `([a-z_.]+)` \|', (ROOT / 'docs/spec/refusals.md').read_text(), re.M)); used = {c.refused for c in written if c.refused} | {a for c in written for _, k, a in c.asks if k == 'stops'}
    if not pick:
        bad += [f'spec: {x} has no case' for x in sorted(listed - used - {'memory'})] + [f'suite: {x} is not in the spec' for x in sorted(used - listed)]
    for b in bad[:60]: print(b)
    print(f'{sum(d[1] for d in done)} programs, {sum(d[2] for d in done)} checks ({len(written)} programs by hand), {len(bad)} wrong, {time.time() - began:.1f} s')
    sys.exit(bool(bad))


if __name__ == '__main__': main()
