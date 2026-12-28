"""Judges a case with a compiled compiler: `compiler(bundle) -> machine code`, then the machine code itself runs."""
import os, re, struct, subprocess, tempfile
from pathlib import Path
ROOT = Path(__file__).parent.parent
def part(name):
    """What a file of core is called in the input: no file of a program can have a `+` in its name."""
    return name.replace('core/', 'core+', 1) if name.startswith('core/') else name
def is_core(name): return name == 'core' or name.startswith('core+')
CORE = {part(p.relative_to(ROOT / 'compiler').with_suffix('').as_posix()): p.read_text() for p in [ROOT / 'compiler/core.sn', *sorted((ROOT / 'compiler/core').glob('*.sn'))]}
# The same runtime with a guard: every piece of memory remembers its size, is poisoned when it is given back and never used again.
GUARD = '''
_allocate = (count: Int) -> Int {
    at = _give(count + 16)
    raw.put(at, count)
    raw.put(at + 8, 7777)
    raw.put(raw.heap() + 1016, raw.word(raw.heap() + 1016) + count + 1)
    at + 16
}
_free = (at: Int, count: Int) {
    if raw.word(at - 8) != 7777 or raw.word(at - 16) != count { _end("memory was given back wrongly", "guard") }
    raw.put(at - 8, 0)
    for i in 0..count / 8 { raw.put(at + i * 8, 0x5D5D5D5D5D5D5D5D) }
    raw.put(raw.heap() + 1016, raw.word(raw.heap() + 1016) - count - 1)
}
'''
def guarded(core):
    out = dict(core)
    for a, b in (('_allocate = (count', '_give = (count'), ('_free = (at', '_take = (at'), ('_Output = (_file: Int) {', '_Output = (_file: Int) {\n    live = (&self) -> Int { raw.word(raw.heap() + 1016) }')):
        found = [n for n, t in out.items() for _ in range(t.count(a))]
        if len(found) != 1: raise ValueError(f'core has no single {a!r} to guard')
        out[found[0]] = out[found[0]].replace(a, b)
    out['core'] += GUARD
    return out
GUARDED = guarded(CORE)
SECONDS = 20
PICK = '''
asked_number = (digits: List(Byte)) -> Int {
    var n = 0
    for c in digits { n := n * 10 + (c - '0').int() }
    n
}
'''


def sources():
    """The compiler, by module path."""
    top = ROOT / 'compiler'; return {part(p.relative_to(top).with_suffix('').as_posix()): p.read_text() for p in sorted(top.rglob('*.sn'))}
def bundle(files, core=CORE):
    """One input: main first, every other file after a line with its name."""
    return (files['main'] + ''.join(f'\n--- {n}.sn\n{t}' for n, t in {**core, **files}.items() if n != 'main')).encode()
def start(program, given=b''):
    return subprocess.run(program if isinstance(program, list) else [program], input=given, capture_output=True, timeout=SECONDS)
def code(error):
    """The code at the end of a refusal or of a stop."""
    m = re.search(rb'\[([a-z_.]+)\]$', error.partition(b'\n')[0]); return m[1].decode() if m else f'nothing it says: {error!r}'


def places(error):
    """The places a stopped program names, as a case writes them: without the name of its own file, and only those of the case."""
    out = []
    for line in error.decode(errors='replace').splitlines()[1:]:
        said = line.strip().removeprefix('main.sn:').removeprefix('tested.sn:')
        if re.search(r' in ask_\d+$', said): break
        out.append(said.removeprefix('and '))
    return out


def tested(program, c):
    from suite import untraced
    r = subprocess.run([program, c.tests][:2 if c.tests else 1], input=b'', stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=SECONDS)
    if (untraced(r.stdout), r.returncode) != (c.prints, c.code): return f'says {r.stdout!r} and ends with {r.returncode}, not {c.prints!r} and {c.code}'


def judge(compiler, c):
    """None when the case holds, else what went wrong."""
    if c.tests is not None and not c.refused: return built([compiler, 'test'], c.files, lambda p: tested(p, c), core=GUARDED)
    if c.asks and not c.refused:
        # The questions go into the file itself, so that they see its private names; a small main picks one by number.
        asked = c.files['main'] + ''.join(f'\nask_{i} = () -> Bool {{ ({e}) == ({a}) }}' if k == '=' else f'\nask_{i} = () {{ _ = {e} }}' for i, (e, k, a) in enumerate(c.asks))
        equal = [i for i, (_, k, _) in enumerate(c.asks) if k == '=']; stops = [i for i, (_, k, _) in enumerate(c.asks) if k == 'stops']
        # Without a main of its own the file gets the small one. Otherwise it moves to a file of another name.
        own = re.search(r'^main = ', asked, re.M); at = 'tested.' if own else ''
        main = ('use tested\n' if own else asked + '\n') + PICK + 'main = (system: System) -> Int {\n    n = asked_number(system.input.read())\n' \
            + f'    if n == {len(c.asks)} {{\n' + ''.join(f'        holds_{i} = {at}ask_{i}()\n        before_{i} = system.out.live()\n        _ = {at}ask_{i}()\n        system.out.print({{ not holds_{i} => "0", system.out.live() == before_{i} => "1", "L" }})\n' for i in equal) + '    }\n' \
            + ''.join(f'    if n == {i} {{ {at}ask_{i}() }}\n' for i in stops) + '    0\n}\n'
        wrong = built(compiler, {**c.files, 'main': main, **({'tested': asked} if own else {})}, lambda p: answers(p, c, equal, stops), core=GUARDED)
        if wrong or c.prints is None: return wrong
    if c.asked: return viewed(compiler, c)
    return built(compiler, c.files, (lambda p: printed(p, c)) if c.prints is not None else None, c)


def helped(compiler, files, core, said):
    """Writes what each help of a refusal says to write, and again while the same mistake stands there once more. It has to be gone then."""
    def about(said): head = said.partition('\n')[0]; return head.split(':')[:2], head.rpartition(' ')[2]
    for n, _ in enumerate(HELP.findall(said)):
        now, still = dict(files), said
        for _ in range(4):
            helps = HELP.findall(still)
            if about(still) != about(said) or not helps: break
            what, where, line, text = helps[min(n, len(helps) - 1)]; home = where or still.partition('.sn:')[0]
            lines = now[home].split('\n'); lines[int(line) - 1] = text; now[home] = '\n'.join(lines)
            still = start(compiler, bundle(now, core)).stderr.decode(errors='replace')
        if about(still) == about(said): return f'the help does not help: {what}: {text}: still {still}'
HELP = re.compile(r'^  try: (.*?)(?:, at (\S+)\.sn:\d+:\d+)?\n    (\d+) \| (.*)$', re.M)
def viewed(compiler, c):
    """What the compiler says when it is asked about a program, where the answer names a line of it."""
    r = subprocess.run([compiler, *c.asked], input=bundle(c.files, CORE), capture_output=True, timeout=SECONDS)
    said = b''.join(l + b'\n' for l in r.stdout.splitlines() if not re.search(rb'\bcore[./]', l))
    if r.returncode or (said or b'\n') != c.prints: return f'asked for {" ".join(c.asked)}: ends with {r.returncode} and says {said.decode()!r}, not {c.prints.decode()!r}'
def built(compiler, files, then, c=None, core=CORE):
    try: r = start(compiler, bundle(files, core))
    except subprocess.TimeoutExpired: return 'the compiler does not end'
    said = r.stderr.decode(errors='replace').strip()
    if r.returncode not in (0, 1, 101): return f'the compiler ends with {r.returncode}: {said[:300]}'
    if c and c.refused:
        if r.returncode == 0: return f'accepted, but should be refused with {c.refused}'
        if code(r.stderr) != c.refused: return f'refused: {said}, not with {c.refused}'
        m = re.match(r'\S+?\.sn:(\d+):(\d+): ', said)
        if not m: return f'refused without a place: {said}'
        if c.line and int(m[1]) != c.line: return f'refused at line {m[1]}, not {c.line}: {said}'
        if c.column and int(m[2]) != c.column: return f'refused at column {m[2]}, not {c.column}: {said}'
        return helped(compiler, files, core, said)
    if r.returncode: return f'refused: {said}'
    if not then: return None
    fd, name = tempfile.mkstemp(dir='/dev/shm')
    try:
        os.write(fd, r.stdout); os.fchmod(fd, 0o700); os.close(fd); return then(name)
    except subprocess.TimeoutExpired: return 'the program does not end'
    finally: os.unlink(name)


def answers(program, c, equal, stops):
    if equal:
        r = start(program, str(len(c.asks)).encode())
        for k, i in enumerate(equal):
            if k >= len(r.stdout): return f'{c.asks[i][0]}: ends with {r.returncode}: {r.stderr.decode(errors="replace").strip()}'
            if r.stdout[k:k + 1] == b'L': return f'{c.asks[i][0]}: memory is not given back'
            if r.stdout[k:k + 1] != b'1': return f'{c.asks[i][0]}: is not {c.asks[i][2]}'
        if r.returncode: return f'ends with {r.returncode}'
    for i in stops:
        r = start(program, str(i).encode())
        if r.returncode != 101: return f'{c.asks[i][0]}: ends with {r.returncode}, should stop with {c.asks[i][2]}'
        if code(r.stderr) != c.asks[i][2]: return f'{c.asks[i][0]}: stops with {r.stderr!r}, not {c.asks[i][2]}'
        if i in c.places and places(r.stderr) != c.places[i]: return f'{c.asks[i][0]}: stops at {", ".join(places(r.stderr))}, not at {", ".join(c.places[i])}'
def printed(program, c):
    with tempfile.TemporaryDirectory(dir='/dev/shm') as t:    # an empty folder, for programs that write files
        r = subprocess.run([program, *c.given], input=b'', stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=SECONDS, cwd=t)    # both outputs, in the order they were written
    if r.stdout != c.prints: return f'prints {r.stdout!r}, not {c.prints!r}'
    if r.returncode != c.code: return f'exits with {r.returncode}, not {c.code}'


GROWS = """main = (system: System) -> Int {
    var last = ["", ""]
    for i in 0..3000000 {
        t = "number {i}"
        last := [t, "{t}{t}"]
    }
    system.out.print("{last[0]}\\n")
    0
}
"""
# Only a proof tells these apart: the values that make them wrong are rare. The last one is true, but needs more than the prover knows.
RULES = [('a == 123456789 => False', 'with a = 123456789, b = 0 the left gives 1 and the right gives 0'),
    ('bits.differ(a, 77777) == 0 => a == 77778', 'with a = '),
    ('a / b => b / a', 'with a = '),
    ('bits.multiply(a, b) => bits.multiply(a, a)', 'with a = '),
    ('a / 10 * 10 + a % 10 => a', ''), ('a % 8 => a - a / 8 * 8', ''), ('a * b => b * a', ''), ('a / -1 => -a', ''),
    ('bits.multiply(a, 10) => bits.shift_left(bits.add(bits.shift_left(a, 2), a), 1)', ''),
    ('bits.differ(a, b) => bits.subtract(bits.either(a, b), bits.both(a, b))', ''),
    ('bits.add(bits.add(a, b), 9) => bits.add(a, bits.add(b, 9))', ''),
    ('bits.multiply(a, bits.add(b, 1)) => bits.add(bits.multiply(a, b), a)', 'be proved [rule.wrong]')]
def proofs(compiler):
    for rule, said in RULES:
        r = start(compiler, bundle({'main': f'rule (a: Int, b: Int) {{ {rule} }}\nmain = () {{ }}'})); why = r.stderr.decode()
        if not said and r.returncode: return f'{rule}: {why}'
        if said and (said not in why or '[rule.wrong]' not in why): return f'{rule}: ends with {r.returncode}: {why}, not with {said!r}'


def applied(compiler):
    """A rule that fits changes the program, one that would change the order of what is seen does not, and neither changes what it says."""
    text = '''shout = (system: &System, n: Int) -> Int { system.out.print("{n} "), n }
main = (system: System) {
    a = 5
    b = 7
    system.out.print("{BODY}\\n")
}
'''
    for rule, body, fits, said in (('rule (a: Int) { bits.multiply(a, 8) => bits.shift_left(a, 3) }', 'bits.multiply(shout(&system, a), 8)', True, b'5 40\n'),
            ('rule (a: Int, b: Int) { bits.subtract(bits.add(a, b), b) => a }', 'bits.subtract(bits.add(a, b), b)', True, b'5\n'),
            ('rule (a: Int, b: Int) { bits.subtract(bits.add(a, b), b) => a }', 'bits.subtract(bits.add(a, b), a)', False, b'7\n'),
            ('rule (a: Bool, b: Bool) { not (a and b) => not a or not b }', '{ not (a == 5 and b == 5) => 1, 2 }', False, b'1\n'),
            ('rule (a: Bool, b: Bool) { not (a and b) => not a or not b }', '{ yes = b == 7, not (a == 5 and yes) => 1, 2 }', True, b'2\n'),
            ('rule (a: Int, b: Int) { bits.add(a, b) => bits.add(b, a) }', 'bits.add(shout(&system, a), shout(&system, b))', False, b'5 7 12\n')):
        got = [start(compiler, bundle({'main': r + '\n' + text.replace('BODY', body)})) for r in (rule, '')]
        if any(g.returncode for g in got): return f'{rule}: {got[0].stderr.decode()}{got[1].stderr.decode()}'
        if (got[0].stdout != got[1].stdout) != fits: return f'{rule} on {body}: should {"" if fits else "not "}apply'
        def printed_by(p): r = start(p); return None if r.stdout == said else f'prints {r.stdout!r}, not {said!r}'
        wrong = built(compiler, {'main': rule + '\n' + text.replace('BODY', body)}, printed_by)
        if wrong: return f'{rule} on {body}: {wrong}'


def stopping(text, expression, code, at):
    """A case that asks one thing, which stops."""
    from suite import Case
    return Case(expression, {'main': text}, [(expression, 'stops', code)], {0: at})


def placed(compiler):
    """A wrong line, column, function or count of places has to be noticed."""
    text = 'half = (n: Int) -> Int { 10 / n }'
    if wrong := judge(compiler, stopping(text, 'half(0)', 'number.zero', ['1:29 in half'])): return wrong
    for at in (['1:30 in half'], ['2:29 in half'], ['1:29 in whole'], [], ['1:29 in half', '1:29 in half']):
        if not judge(compiler, stopping(text, 'half(0)', 'number.zero', at)): return f'{at} passes'


HUNGRY = """main = () {
    var all: List(Int) = []
    while True { all.push!(1) }
}
"""
def hungry(compiler):
    """Memory that runs out says where it was asked for."""
    def run(p):
        r = subprocess.run(['prlimit', f'--as={64 << 20}', p], capture_output=True, timeout=SECONDS)
        if r.returncode != 101 or r.stderr != b'stopped: there is no memory left [memory]\n  main.sn:3:27 in main\n': return f'ends with {r.returncode}: {r.stderr!r}'
    return built(compiler, {'main': HUNGRY}, run)


NAMED = """Cart = (items: List(Int)) {
    total = (self) -> Int { self.items.size() }
}
main = (system: System) {
    twice = (n: Int) -> Int { n * 2 }
    system.out.print("{Cart([twice(1)]).total()}\\n")
}
"""
def functions(program):
    """The names of the functions in the symbol table of an ELF file."""
    at, = struct.unpack_from('<Q', program, 40)
    each, count = struct.unpack_from('<HH', program, 58)
    if not at: return []
    headers = [struct.unpack_from('<IIQQQQIIQQ', program, at + i * each) for i in range(count)]
    table = next(h for h in headers if h[1] == 2)
    strings = headers[table[6]][4]
    names = []
    for i in range(1, table[5] // table[9]):
        name, _, _, _, _ = struct.unpack_from('<IBBHQ', program, table[4] + i * table[9])
        names.append(program[strings + name:program.index(b'\0', strings + name)].decode())
    return names
def symbols(compiler):
    """On request the functions have names for other programs, and nothing that is loaded changes. Without it there is nothing more."""
    files = {n: t for n, t in sources().items() if not is_core(n)}
    off = 'generator.symbols := False'
    if files['main'].count(off) != 1: return f'main.sn has no single {off!r}'
    asking = {**files, 'main': files['main'].replace(off, 'generator.symbols := True')}
    # Both are built by the compiler that is judged, so that only the asking differs.
    def naming(silent, p):
        got = [start(c, bundle({'main': NAMED})) for c in (silent, p)]
        if any(r.returncode for r in got): return f'refused: {got[0].stderr!r} {got[1].stderr!r}'
        plain, named = (r.stdout for r in got)
        if functions(plain): return 'there are names that nobody asked for'
        missing = {'main.main', 'main.Cart.total', 'main.main.closure'} - set(functions(named))
        if missing: return f'no {missing} in {functions(named)}'
        size, = struct.unpack_from('<Q', plain, 96)
        same = [(0, 40), (48, 58), (64, size)]
        if size != len(plain) or any(plain[a:b] != named[a:b] for a, b in same): return 'what is loaded is not the same'
    return built(compiler, files, lambda silent: built(compiler, asking, lambda p: naming(silent, p)))


def wordings(compiler, cases):
    """What people read when a program is refused, word for word. `SNAPSHOTS=overwrite` takes what is said now, to be read in the diff."""
    path = ROOT / 'tests/suite/said.txt'; refused = [c for c in cases if c.refused]
    now = [f'=== {c.where}: {c.name}\n{start(compiler, bundle(c.files)).stderr.decode().rstrip()}\n' for c in refused]
    if os.environ.get('SNAPSHOTS') == 'overwrite': path.write_text('\n'.join(now))
    # A help that changes nothing has to be noticed.
    broken = {'main': 'f = (a: Int) { a := 2 }'}; said = start(compiler, bundle(broken)).stderr.decode() + '  try: nothing\n    1 | ' + broken['main'] + '\n'
    if not helped(compiler, broken, CORE, said): return ['said: a help that does not help is no longer noticed'], 0, len(now)
    then = [f'=== {x.rstrip()}\n' for x in path.read_text().split('=== ')[1:]]
    return [f'said: now {n}' for n in now if n not in then] + [f'said: before {t}' for t in then if t not in now], 0, len(now)


def unasked(compiler):
    """Tests cost nothing in a program: with and without them it is the same bytes."""
    program = 'Box = (n: Int)\nmain = (system: System) { system.out.print("{Box(1).n}\\n") }\n'
    tests = 'test "one" {\n    xs = [Box(2)]\n    xs == [Box(2)]\n    xs[0].n < 3 and Some("a") is Some(_)\n}\n'
    got = [start(compiler, bundle({'main': text})) for text in (program, program + tests)]
    if any(g.returncode for g in got): return got[1].stderr.decode()
    if got[0].stdout != got[1].stdout: return 'a test changes the program that is written when nobody asks for it'


def whole(compiler):
    """What no single case shows: the compiler compiling itself with the guard, and a long program in little memory."""
    files = {n: t for n, t in sources().items() if not is_core(n)}
    def again(p):
        r = subprocess.run([p], input=bundle(files), capture_output=True, timeout=SECONDS)
        if r.returncode: return f'ends with {r.returncode}: {r.stderr.decode(errors="replace")[:300]}'
        plain.append(r.stdout)
        if plain[0] != r.stdout: return 'writes another program than without the guard'
    plain = []
    def small(p):
        r = subprocess.run(['prlimit', f'--as={64 << 20}', p], capture_output=True, timeout=SECONDS)
        if r.returncode or r.stdout != b'number 2999999\n': return f'ends with {r.returncode}: {r.stderr!r}'
    done = {'the compiler compiles itself': built(compiler, files, again), 'the compiler compiles itself with guarded memory': built(compiler, files, again, core=GUARDED), 'a long program in 64 MB': built(compiler, {'main': GROWS}, small), 'rules are proved': proofs(compiler), 'rules are applied': applied(compiler), 'a wrong place is noticed': placed(compiler), 'no memory says where': hungry(compiler), 'names on request': symbols(compiler), 'tests cost nothing': unasked(compiler)}
    return [f'whole: {n}: {w}' for n, w in done.items() if w], len(done), len(done)
