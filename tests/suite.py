"""Runs the snacc suite against a compiler, `$SNACC` or bin/snacc. Cases are described in tests/README.md."""
import ctypes, os, re, resource, signal, sys, time
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass, field
from pathlib import Path
ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT / 'tests'))
import native
COMPILER = os.environ.get('SNACC') or str(ROOT / 'bin/snacc')
# The whole suite stays under 8 GB, whatever a program does: this many processes with this much each. $WORKERS is for machines with more.
WORKERS, MEMORY = int(os.environ.get('WORKERS') or min(8, os.cpu_count() or 1)), 1 << 30
DIES_WITH_PARENT = 1    # PR_SET_PDEATHSIG of linux/prctl.h
def limited():
    """How a worker starts."""
    resource.setrlimit(resource.RLIMIT_AS, (MEMORY, MEMORY))
    if ctypes.CDLL(None, use_errno=True).prctl(DIES_WITH_PARENT, signal.SIGKILL): raise OSError(ctypes.get_errno(), 'prctl')


@dataclass
class Case:
    name: str; files: dict; asks: list = field(default_factory=list)    # (expression, '=' or 'panics', answer)
    places: dict = field(default_factory=dict)    # number of a question that stops -> where it says so
    refused: str = ''; line: int = 0; column: int = 0; prints: bytes = None; where: str = ''; code: int = 0; given: tuple = (); asked: tuple = ()
    tests: str = None    # which tests are run, '' for all; `prints` is then what their program says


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
                if kind not in ('=', 'panics'): raise ValueError(f'{path}: {name}: {lines[i]!r} is not an answer')
                if kind == 'panics':
                    answer, at, places = answer.partition(' at ')
                    if at: c.places[len(c.asks)] = places.split(', ')
                c.asks.append((l[3:], kind, answer))
            elif l.startswith('refused '): c.refused, _, column = l[8:].strip().partition(' at '); c.column = int(column or 0)
            elif l.startswith('exits '): c.code = int(l[6:])
            elif l.startswith('given '): c.given = tuple(l[6:].split())
            elif l.strip() == 'prints' or l.startswith('asked ') or (asked := re.fullmatch(r'tests(?: "(.*)")?', l)):
                if l.startswith('asked '): c.asked = tuple(l[6:].split())
                elif l.strip() != 'prints': c.tests = asked[1] or ''
                c.prints = '\n'.join(lines[i + 1:]).strip('\n').encode() + b'\n'; break
            else: text.append(l)
            i += 1
        c.files[current] = '\n'.join(text)
        # The line end before the next case is not part of what a file holds.
        for n in c.files: c.files[n] = c.files[n].removesuffix('\n') if '.' in n else c.files[n]
        c.files.setdefault('main', '')
        for t in c.files.values():
            for k, l in enumerate(t.split('\n'), 1):
                if l.endswith('// here'): c.line = k
        if not (c.asks or c.refused or c.prints is not None): raise ValueError(f'{path}: {name}: nothing is asked')
        out.append(c)
    return out


def untraced(out):
    """What a program says, without the calls that led to where it stopped."""
    return re.sub(rb'^(panic: .*\n)(?:  (?:\S+\.sn:\d+:\d+ in .*|and \d+ more)\n)+', rb'\1', out, flags=re.M)


def examples():
    """Every example of the spec, as a file or as lines of a function. Those marked `parts` need files that are not shown, so they only have to be written right. One marked `refused` is something the compiler says, one marked `tests` what the tests of the example before it say."""
    bad, count, said = [], 0, (ROOT / 'tests/suite/said.txt').read_text()
    for path in sorted((ROOT / 'docs/spec').glob('*.md')):
        text = path.read_text(); before = None
        for m in re.finditer(r'^```(\w*)\n(.*?)^```', text, re.S | re.M):
            if m[1] == 'grammar': continue
            count += 1; at = f'spec: {path.name}:{text[:m.start()].count(chr(10)) + 1}'
            if m[1] == 'tests':
                if wrong := native.judge(COMPILER, Case('', {'main': before}, tests='', prints=m[2].encode(), code=int(', 0 failed' not in m[2]))): bad.append(f'{at}: {wrong}')
                continue
            if m[1] == 'refused':
                if m[2] not in said: bad.append(f'{at}: the compiler never says this: {m[2]}')
                continue
            errors = []; before = m[2]
            for source in (m[2], 'example := (sys: System, source: str) {\n' + m[2] + '\n}'):
                r = native.make(COMPILER, {'main': source}, command='check')
                if r.returncode == 0 or m[1] == 'parts' and not native.code(r.stderr).startswith(('text.', 'grammar.')): break
                errors.append(r.stderr.decode())
            else: bad.append(f'{at}: ' + ', or in a function: '.join(errors))
    return bad, count, count


def control():
    """An assertion that does not hold has to be noticed: a case that expects it to pass is judged wrong."""
    wrong = native.judge(COMPILER, Case('control', {'main': 'main := () {}\ntest "no" { 1 + 1 == 3 }'}, tests='', prints=b'1 passed, 0 failed\n'))
    return ([] if wrong and 'assertion failed' in wrong else [f'control: an assertion that does not hold is not noticed: {wrong}']), 1, 1


def group(cases):
    """Judges cases: what went wrong, how many programs, how many checks."""
    bad, programs, checks = [], 0, 0
    for c in cases:
        programs += 1; checks += max(1, len(c.asks))
        try: wrong = native.judge(COMPILER, c)
        except Exception as e:
            import traceback; wrong = 'the judge itself failed: ' + ' | '.join(traceback.format_exception_only(e))[:300] + ' at ' + ' < '.join(f'{f.name}:{f.lineno}' for f in traceback.extract_tb(e.__traceback__)[-1:-5:-1])
        if wrong: bad.append(f'{c.where}: {c.name}: {wrong}')
    return bad, programs, checks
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
        jobs = [pool.submit(examples), pool.submit(control), pool.submit(group, chosen(written, pick)), *(pool.submit(piece, i, pick) for i in pieces)]; jobs += [pool.submit(native.whole, COMPILER), pool.submit(native.wordings, COMPILER, written)]; done = [j.result() for j in jobs]
    bad = [b for d in done for b in d[0]]
    # Every code the spec lists needs a case, and no case may use a code the spec does not list.
    listed = set(re.findall(r'^\| `([a-z_.]+)` \|', (ROOT / 'docs/spec/refusals.md').read_text(), re.M)); used = {c.refused for c in written if c.refused} | {a for c in written for _, k, a in c.asks if k == 'panics'}
    if not pick:
        bad += [f'spec: {x} has no case' for x in sorted(listed - used - {'memory'})] + [f'suite: {x} is not in the spec' for x in sorted(used - listed)]
    for b in bad[:60]: print(b)
    print(f'{sum(d[1] for d in done)} programs, {sum(d[2] for d in done)} checks ({len(written)} programs by hand), {len(bad)} wrong, {time.time() - began:.1f} s')
    sys.exit(bool(bad))


if __name__ == '__main__': main()
