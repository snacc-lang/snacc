"""The names a running program sees."""


class Scope:
    __slots__ = ('names', 'up')
    def __init__(self, up, names=None): self.names, self.up = {} if names is None else names, up
    def find(self, name):
        s = self
        while s:
            if name in s.names: return s
            s = s.up
