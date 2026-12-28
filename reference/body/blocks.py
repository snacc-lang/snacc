"""Blocks and their lines, and what is moved or lent once a branch or a loop is over."""
from kinds import *
from parse.tree import Node
from .loans import Local
from .places import Place


class Blocks:
    # Blocks and lines.
    def block(self, node, want, scope=True):
        if scope: self.push()
        want = plain(want) if want is not None else None; out = want if want is not None else Var(); lent, arms, ended, last, exits = [], [], False, UNIT, []
        def arm(value, line):
            nonlocal lent
            saved = dict(self.moved); unit = want == UNIT
            got, l = self.use(value, None if unit else out)
            if not isinstance(plain(got), Never) and not self.gone(value, got):
                arms.append(line); self.leaves(l, len(self.scopes), line); lent += l; exits.append(dict(self.moved))
                if unit: self.refuse('arm.nowhere', 'this block has no value; say return, break or continue, or use if', line)
            self.moved = saved
        for i, line in enumerate(node.lines):
            if ended: self.refuse('line.never', 'this line can never run', line)
            final = i == len(node.lines) - 1
            if line.kind == 'arm':
                self.push(); self.test(line.test); arm(line.value, line); self.pop(); last = UNIT
            elif line.kind in ('define', 'variable', 'change', 'if', 'loop', 'each'): ended = self.define(line, arm) if line.kind == 'define' else self.line(line); last = NEVER if ended else UNIT
            else:
                if final and want != UNIT: last, l = self.use(line, out); lent += l
                else:
                    last, _ = self.use(line)
                    if line.parts.get('claim') and plain(last) == self.bool(): line.parts['holds'] = True; last = UNIT
                    elif plain(last) != UNIT and not isinstance(plain(last), Never):
                        if isinstance(plain(last), Var): self.agree(last, UNIT, line)
                        else: self.refuse('line.unused', f'this {show(last)} is not used; say _ = ... to drop it', line)
                ended = isinstance(plain(last), Never) or self.never(line)
                if ended: last = NEVER
        value = bool(node.lines) and node.lines[-1].kind not in ('arm', 'define', 'variable', 'change', 'if', 'loop', 'each')
        if not ended and not value:
            if arms: self.refuse('block.value', 'no value is given when no arm holds', node.lines[-1])
            if isinstance(want, Never): self.refuse('block.value', 'this can come to its end, and what gives Never does not', node)
            if want is not None and not isinstance(want, Var) and want != UNIT: self.refuse('block.value', f'this block has to give {show(want)}', node)
            if isinstance(plain(out), Var): self.same(out, UNIT)
        if arms and plain(out) == UNIT: self.refuse('arm.nowhere', 'this block has no value; say return, break or continue, or use if', arms[0])
        if not ended:
            for m in exits: self.moved.update(m)
        elif exits:
            self.moved = {}
            for m in exits: self.moved.update(m)
        if scope: self.leaves(lent, len(self.scopes), node); self.pop()
        return (NEVER if ended and not arms else out), lent
    def gone(self, e, t): return self.never(e)

    def line(self, line):
        """A line without a value. Gives whether nothing can follow it."""
        k = line.kind
        if k == 'variable':
            want = self.file.type(line.type, self.of, self.me) if line.type else None; t, lent = self.use(line.value, want)
            if isinstance(plain(t), Never): self.refuse('line.never', 'this never gives a value', line)
            if isinstance(plain(t), Ref) and plain(t).var: self.refuse('type.mismatch', 'a &var is kept by a name that does not change', line)
            self.leaves(lent, len(self.scopes) + 1, line); self.name(line.name, t, line.at, True, lent)
        elif k == 'change':
            p = self.place(line.place) if self.is_place(line.place) else None
            if p is None or p.root and p.root.depth == 0:
                if p is None and line.place.kind == 'name' and not self.find(line.place.name) and line.place.name not in self.file.values: self.refuse('name.unknown', f'{line.place.name} is not defined', line.place)
                self.refuse('change.fixed', 'this cannot be changed', line.place)
            while isinstance(plain(p.type), Ref) and plain(p.type).var: p = self.through(p)
            if not p.can: self.refuse('change.fixed', f'{p.root.name if p.root else "this"} is not a var', line.place)
            t, lent = self.use(line.value, p.type)
            if not p.path and not p.through: self.moved.pop(p.root, None)
            self.access(p, 'change', line)
            if p.through: self.owned(p.type, line)
            elif keeps(p.type) and p.root: self.keep_in(p.root, lent, line)
        elif k == 'if':
            self.push(); self.test(line.test); before = dict(self.moved); t, _ = self.block(line.body, UNIT); self.pop(); one = self.moved; self.moved = before
            a = isinstance(plain(t), Never); b = False
            if line.other: b = self.line(line.other) if line.other.kind == 'if' else isinstance(plain(self.block(line.other, UNIT)[0]), Never)
            other = self.moved; self.moved = {**({} if a else one), **({} if b else other)}
            return a and b
        elif k in ('loop', 'each'): return self.loop(line)
        return False

    def define(self, line, arm):
        want = self.file.type(line.type, self.of, self.me) if line.type else None; left = line.left
        if left.kind in ('bind', 'any'):
            t, lent = self.use(line.value, want)
            if isinstance(plain(t), Never): self.refuse('line.never', 'this never gives a value', line)
            if line.otherwise: self.refuse('choose.never', 'a name always fits, so the else is never reached', line)
            self.leaves(lent, len(self.scopes) + 1, line)
            if left.kind == 'bind':
                l = self.name(left.name, t, left.at, lent=lent)
                if line.value.kind == 'function': l.params = tuple(p.name for p in line.value.params)
            return False
        before = dict(self.moved); t, lent = self.use(line.value, want)
        if line.otherwise:
            # The value is there, its names are not. One that has a name stays under it when it does not fit.
            now = self.moved; self.moved = before if self.is_place(line.value) else dict(now)
            self.push(); arm(line.otherwise, line.otherwise); self.pop(); self.moved = now
        self.push(); self.bind(left, t, 'ref' if isinstance(plain(t), Ref) else '', lent); t = bare(t); found = self.scopes.pop()
        always = self.covers([self.row(left)], Node('any', left.at), t)
        if always and line.otherwise: self.refuse('choose.never', 'this pattern always fits, so the else is never reached', line)
        if not always and not line.otherwise: self.refuse('pattern.may_fail', 'this pattern may not fit; add else => ...', line)
        for n, l in found.items():
            if isinstance(n, str): self.leaves([x for x in l.lent if x.root.depth == 1 << 30], len(self.scopes) + 1, line); self.name(n, l.type, left.at, lent=l.lent)
        return False

    def loop(self, line):
        self.push(); depth = len(self.scopes) - 1; again = []; state = dict(before=dict(self.moved), depth=depth, breaks=[], again=lambda: None)
        if line.kind == 'each':
            v = line.over
            if v.kind == 'range': self.look(v.a, Int); self.look(v.b, Int); self.item(line.left, Int, ())
            else:
                var = v.kind == 'lend' and v.var; stays = self.is_place(v) or v.kind == 'lend'; item = None
                if stays: p = self.follow(self.place(v.of if v.kind == 'lend' else v)); t = plain(p.type)
                else: came, lent = self.use(v); stays = isinstance(plain(came), Ref); p = self.follow(Place(came, None)); t = plain(p.type)
                if isinstance(t, Var): self.refuse('type.unclear', 'say what type this is', v)
                if t == Text: item = Byte; lent = self.lend(p, False, v) if p.root else lent; self.hidden(self.quiet(lent))
                elif isinstance(t, Named) and t.decl is LIST:
                    item = plain(t.args[0])
                    if self.is_place(v) or v.kind == 'lend': lent = self.lend(p, var, v)
                    self.hidden(lent)
                    if var: item = Ref(True, item)
                    elif stays and moves(item): item = Ref(False, item)
                else:
                    m = self.member(t, 'next!', v); gives = plain(m.type.gives) if m else None
                    if not m or m.how != '&var' or m.type.params or not isinstance(gives, Named) or gives.decl is not self.file.core.kind('Option'): self.refuse('type.mismatch', f'{show(t)} cannot be looped over', v)
                    behind = v.kind == 'lend' or isinstance(plain(self.place(v).type if self.is_place(v) else came), Ref); item = gives.args[0]
                    if self.is_place(v) or v.kind == 'lend': lent = self.lend(p, True, v) if behind else self.use(v)[1]
                    self.hidden(lent)
                    if behind: again = lent; state['again'] = lambda: self.again(lent, depth, line)
                    else: lent = self.kept_here(t, lent)
                self.item(line.left, item, self.called((Ref(True, t),), item, lent) if t != Text else ())
            state['before'] = dict(self.moved)
        elif line.test: self.test(line.test)
        after = dict(self.moved); held = self.held(depth); self.loops.append(state); t, _ = self.block(line.body, UNIT)
        # What a round lent is still lent in the next one, so the body has to be right with that too.
        while (now := self.held(depth)) > held:
            held = now; self.moved = dict(state['before'])
            if line.kind == 'loop' and line.test: self.test(line.test)
            after = dict(self.moved); t, _ = self.block(line.body, UNIT)
        self.loops.pop()
        if not isinstance(plain(t), Never): self.round(state)
        self.moved = after
        for b in state['breaks']: self.moved.update({k: v for k, v in b.items() if k.depth <= depth})
        self.pop()
        return line.kind == 'loop' and not line.test and not state['breaks']

    def item(self, left, t, lent):
        """One item of a loop, under its name or taken apart."""
        if left.kind == 'any': return
        if left.kind == 'bind': return self.name(left.name, t, left.at, lent=lent)
        t = plain(t); how = ''
        if isinstance(t, Ref): how = 'var' if t.var else 'ref'; t = plain(t.of)
        self.bind(left, t, how, lent)
        if not self.covers([self.row(left)], Node('any', left.at), bare(t)): self.refuse('pattern.may_fail', 'this pattern may not fit, and a loop skips nothing', left)
    def kept_here(self, t, lent):
        """An iterator without a name of its own stays until the loop is done, and what it gives may point into it."""
        own = Local('', t, True, len(self.scopes), list(lent)); self.scopes[-1][own] = own
        return self.lent_out(Place(t, own, (), True, '', list(lent)), True)
    def again(self, lent, depth, at):
        """The next round changes the iterator, so nothing outside can still point into it."""
        roots = [x.root for x in lent]
        for s in self.scopes[:depth]:
            for l in s.values():
                if any(l is r for r in roots): continue
                for old in l.lent:
                    for new in lent:
                        if new.var: self.clash(old, new.root, new.path, '&var', at)
    def round(self, loop):
        loop['again']()
        for l, at in self.moved.items():
            if l not in loop['before'] and l.depth <= loop['depth']: self.refuse('move.used', f'{l.name} moves here and is needed again in the next round', at)
