"""Times the programs here against the same ones in C: `python3 bench/run.py [compiler]`. Times are the best of five, in milliseconds."""
import subprocess, sys, tempfile, time
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent / 'tests'))
import native

SNACC = sys.argv[1] if len(sys.argv) > 1 else HERE.parent / 'bin/snacc'
C = {'gcc -O0': ['-O0'], 'gcc -O1': ['-O1'], 'gcc -O2': ['-O2']}


def best(program):
    times, said = [], None
    for _ in range(5):
        at = time.perf_counter(); said = subprocess.run([program], capture_output=True, check=True).stdout; times.append(time.perf_counter() - at)
    return min(times) * 1000, said


with tempfile.TemporaryDirectory() as t:
    print(f'{"":8}{"snacc":>10}' + ''.join(f'{n:>10}' for n in C) + f'{"bytes":>10}')
    for source in sorted(HERE.glob('*.sn')):
        program = Path(t) / source.stem
        program.write_bytes(subprocess.run([SNACC], input=native.bundle({'main': source.read_text()}), capture_output=True, check=True).stdout); program.chmod(0o755)
        ours, said = best(program); row = [ours]
        for flags in C.values():
            other = Path(t) / 'c'; subprocess.run(['gcc', *flags, source.with_suffix('.c'), '-o', other], check=True)
            took, theirs = best(other); row.append(took)
            if theirs != said: sys.exit(f'{source.stem}: snacc says {said!r} and C {theirs!r}')
        print(f'{source.stem:8}' + ''.join(f'{r:10.0f}' for r in row) + f'{program.stat().st_size:10}')
