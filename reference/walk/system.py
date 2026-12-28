"""The outside of a program: where it writes and reads."""
import errno
import os
import subprocess
import time

from .values import NONE, UNIT, Byte, Group, err, ok, some


class Output:
    def __init__(self, write): self.send = write
    def do(self, name, v=None):
        if name == 'is_terminal': return self.send.__self__.isatty() if hasattr(getattr(self.send, '__self__', None), 'isatty') else False
        self.send(v if name == 'print' else bytes(v)); return UNIT
class Input:
    def __init__(self, read): self.read = read
class Files:
    def do(self, name, path=b'.', *more):
        if b'\0' in path: return err(path, errno.EINVAL)
        try: return ok(getattr(self, '_' + name)(path, *more))
        except OSError as e: return err(path, e.errno)
    def _read(self, path):
        with open(path, 'rb') as f: return [Byte(b) for b in f.read()]
    def _write(self, path, given):
        with open(path, 'wb') as f: f.write(bytes(given))
        return UNIT
    def _list(self, path): return [Group(('name', 'folder'), [n, os.path.isdir(os.path.join(path, n))]) for n in sorted(os.listdir(path))]
    def _move(self, path, to): os.rename(path, to); return UNIT
    def _remove(self, path): (os.rmdir if os.path.isdir(path) and not os.path.islink(path) else os.unlink)(path); return UNIT
    def _here(self, path): return os.getcwdb()
    def _make_folder(self, path): os.mkdir(path, 0o755); return UNIT
    def _hold(self, given):
        file = os.memfd_create('held'); os.write(file, bytes(given)); return f'/proc/{os.getpid()}/fd/{file}'.encode()
    def _allow_running(self, path): os.chmod(path, 0o755); return UNIT
class System(Group):
    """What main is given, with what follows the name of the program."""
    def __init__(self, out, error, read, given=()): super().__init__(('out', 'error', 'input', 'files'), [Output(out), Output(error), Input(read), Files()]); self.given = given
    def do(self, name, *given):
        if name == 'arguments': return list(self.given)
        if name == 'environment': found = os.environb.get(given[0]); return NONE if found is None else some(found)
        if name == 'run':
            path, arguments = given
            for one in (path, *arguments):
                if b'\0' in one: return err(one, errno.EINVAL)
            # A path is a path: without a / Python would look the name up in PATH.
            start = path if b'/' in path else b'./' + path
            try: code = subprocess.run([start, *arguments]).returncode
            except OSError as e: return err(path, e.errno)
            return ok(code if code >= 0 else 128 - code)
        return time.monotonic_ns()
