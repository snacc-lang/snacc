"""How strong is the suite? Breaks reference/ in one small place at a time and counts the breaks nobody notices."""
import ast, random, shutil, subprocess, sys, tempfile, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
ROOT = Path(__file__).parent.parent
COPIED = ('reference', 'tests', 'docs', 'compiler')
LIMIT = 60    # seconds; a break that makes the suite hang counts as noticed
SWAP = {ast.Eq: ast.NotEq, ast.NotEq: ast.Eq, ast.Lt: ast.LtE, ast.LtE: ast.Lt, ast.Gt: ast.GtE, ast.GtE: ast.Gt, ast.Is: ast.IsNot, ast.IsNot: ast.Is, ast.In: ast.NotIn, ast.NotIn: ast.In,
        ast.And: ast.Or, ast.Or: ast.And, ast.Add: ast.Sub, ast.Sub: ast.Add}


def places(tree):
    """Every place that can be broken, as a function that breaks it."""
    for n in ast.walk(tree):
        if isinstance(n, ast.Compare) and type(n.ops[0]) in SWAP: yield n.lineno, 'comparison', lambda n=n: n.ops.__setitem__(0, SWAP[type(n.ops[0])]())
        elif isinstance(n, (ast.BoolOp, ast.BinOp)) and type(n.op) in SWAP: yield n.lineno, 'operator', lambda n=n: setattr(n, 'op', SWAP[type(n.op)]())
        elif isinstance(n, ast.UnaryOp) and isinstance(n.op, ast.Not): yield n.lineno, 'not', lambda n=n: (setattr(n, 'op', ast.Not()), setattr(n, 'operand', ast.UnaryOp(ast.Not(), n.operand)))
        elif isinstance(n, ast.Constant) and isinstance(n.value, bool): yield n.lineno, 'constant', lambda n=n: setattr(n, 'value', not n.value)
        for part in ('body', 'orelse'):
            lines = getattr(n, part, None)
            if isinstance(lines, list) and not isinstance(n, (ast.Module, ast.ClassDef)):
                for i, l in enumerate(lines):
                    if isinstance(l, (ast.Expr, ast.Assign, ast.AugAssign)) and not (isinstance(l, ast.Expr) and isinstance(l.value, ast.Constant)): yield l.lineno, 'dropped line', lambda lines=lines, i=i: lines.__setitem__(i, ast.copy_location(ast.Pass(), lines[i]))


def main():
    with tempfile.TemporaryDirectory() as kept:
        # A snapshot, so that editing while this runs changes nothing.
        for d in COPIED: shutil.copytree(ROOT / d, Path(kept) / d, ignore=shutil.ignore_patterns('__pycache__'))
        measure(Path(kept))
def measure(root):
    count, seed = int(sys.argv[1]), int(sys.argv[2]); spots = []
    for path in sorted((root / 'reference').rglob('*.py')):
        f = path.relative_to(root / 'reference').as_posix(); text = path.read_text(); skip = next((i for i, l in enumerate(text.split('\n'), 1) if l.startswith('def deep')), 1 << 30) if f == 'run.py' else 1 << 30
        spots += [(f, i, line, kind) for i, (line, kind, _) in enumerate(places(ast.parse(text))) if line < skip]
    began = time.time(); healthy = subprocess.run([sys.executable, root / 'tests/suite.py', '--one'], capture_output=True, text=True)
    if healthy.returncode: sys.exit('the suite fails without any break; fix that first\n' + healthy.stderr)
    if (took := time.time() - began) > LIMIT / 4: sys.exit(f'the suite takes {took:.0f} s, too close to the limit of {LIMIT} s to tell slow from broken')
    picked = random.Random(seed).sample(spots, min(count, len(spots)))
    def attempt(spot):
        f, i, line, kind = spot
        with tempfile.TemporaryDirectory() as where:
            for d in COPIED: shutil.copytree(root / d, Path(where) / d, ignore=shutil.ignore_patterns('__pycache__'))
            path = Path(where) / 'reference' / f; tree = ast.parse(path.read_text()); list(places(tree))[i][2](); path.write_text(ast.unparse(ast.fix_missing_locations(tree)))
            try: return subprocess.run([sys.executable, 'tests/suite.py', '--one'], cwd=where, capture_output=True, timeout=LIMIT).returncode != 0
            except subprocess.TimeoutExpired: return True
    with ThreadPoolExecutor(10) as pool: caught = list(pool.map(attempt, picked))
    for (f, _, line, kind), c in sorted(zip(picked, caught)):
        if not c: print(f'{f}:{line}: {kind}: {(root / "reference" / f).read_text().split(chr(10))[line - 1].strip()[:150]}')
    print(f'{sum(caught)} of {len(caught)} breaks noticed, out of {len(spots)} possible')


if __name__ == '__main__': main()
