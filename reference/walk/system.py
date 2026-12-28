"""The outside of a program: where it writes and reads."""
import errno
import os
import time

from .values import UNIT, Byte, Group, err, ok


class Output:
    def __init__(self, write): self.send = write
    def do(self, name, v): self.send(v if name == 'print' else bytes(v)); return UNIT
class Input:
    def __init__(self, read): self.read = read
class Files:
    def do(self, name, path, *more):
        if b'\0' in path: return err(path, errno.EINVAL)
        try: return ok(getattr(self, '_' + name)(path, *more))
        except OSError as e: return err(path, e.errno)
    def _read(self, path):
        with open(path, 'rb') as f: return [Byte(b) for b in f.read()]
    def _write(self, path, given):
        with open(path, 'wb') as f: f.write(bytes(given))
        return UNIT
    def _list(self, path): return [Group(('name', 'folder'), [n, os.path.isdir(os.path.join(path, n))]) for n in sorted(os.listdir(path))]
    def _allow_running(self, path): os.chmod(path, 0o755); return UNIT
class System(Group):
    """What main is given, with what follows the name of the program."""
    def __init__(self, out, error, read, given=()): super().__init__(('out', 'error', 'input', 'files'), [Output(out), Output(error), Input(read), Files()]); self.given = given
    def do(self, name): return list(self.given) if name == 'arguments' else time.monotonic_ns()
