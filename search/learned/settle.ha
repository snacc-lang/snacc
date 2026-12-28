// What x86.sn makes of instructions under a table, done here so that a table is judged without a build.
use search::machine;
use search::rule;
use sort;
use sort::cmp;

// An instruction of the compiler with its value.
export type op = struct { kind: u32, value: i64 };

export type settled = struct {
	ops: []op,
	used: []u32, // how often each rule was
};

export fn discard(s: settled) void = {
	free(s.ops);
	free(s.used);
};

type applying = struct {
	t: *table,
	ends: []bool, // by number: whether nothing runs after it
	by: [][]size, // by the last of the window: the rules to try, in order
	label: u32,
	ended: bool,
	out: settled,
};

fn add(a: *applying, kind: u32, value: i64) void = {
	if (a.ended && kind != a.label) return;
	a.ended = a.ends[kind: size];
	append(a.out.ops, op { kind = kind, value = value })!;
	for (let i .. a.by[kind: size]) {
		const r = &a.t.rules[i];
		if (!fits(a.out.ops, r)) continue;
		const n = len(r.window);
		let old: [4]i64 = [0...];
		for (let j = 0z; j < n; j += 1) old[j] = a.out.ops[len(a.out.ops) - n + j].value;
		a.out.used[i] += 1;
		a.out.ops = a.out.ops[..len(a.out.ops) - n];
		a.ended = false;
		for (let j = 0z; j < len(r.out); j += 1) add(a, r.out[j], old[r.picks[j]]);
		return;
	};
};

fn fits(ops: []op, r: *rewrite) bool = {
	const n = len(r.window);
	if (len(ops) < n) return false;
	const last = ops[len(ops) - n..];
	for (let i = 0z; i < n; i += 1) {
		if (last[i].kind != r.window[i]) return false;
	};
	for (let i = 0z; i < n; i += 1) {
		switch (r.guards[i]) {
		case rule::guard::ZERO => if (last[i].value != 0) return false;
		case rule::guard::SAME => if (last[i].value != last[i - 1].value) return false;
		case rule::guard::ANY => void;
		};
	};
	return true;
};

export fn settle(t: *table, ops: []op, label: u32) settled = {
	let most = highest(t);
	if (label > most) most = label;
	for (let o .. ops) {
		if (o.kind > most) most = o.kind;
	};
	let a = applying {
		t = t,
		ends = alloc([false...], most + 1: size)!,
		by = alloc([[]...], most + 1: size)!,
		label = label,
		out = settled { ... },
		...
	};
	// With no rules there is nothing to repeat, which neither `alloc` nor `append` of a repeated value takes.
	for (let i = 0z; i < len(t.rules); i += 1) append(a.out.used, 0)!;
	for (let e &.. t.kinds) a.ends[e.number: size] = rule::halts(&e.kind);
	for (let i = len(t.rules); i > 0; i -= 1) {
		const window = t.rules[i - 1].window;
		append(a.by[window[len(window) - 1]: size], i - 1)!;
	};
	for (let o .. ops) add(&a, o.kind, o.value);
	free(a.ends);
	for (let l .. a.by) free(l);
	free(a.by);
	return a.out;
};

// Twice what a rule saves less what it costs to carry, so that halves stay whole.
fn gain(r: *rewrite, used: u32) i64 = {
	const saved = 2 * r.saved.bytes + r.saved.instructions + r.saved.accesses;
	return used: i64 * saved: i64 - 4 * (len(r.window) + len(r.out) + 1): i64;
};

// Drops what does not earn its own bytes, until everything left does and there are numbers for it.
export fn paying(t: table, ops: []op, label: u32) table = {
	let t = t;
	let floor = 0i64;
	for (true) {
		const s = settle(&t, ops, label);
		defer discard(s);
		let gains: []i64 = [];
		defer free(gains);
		let left: []rewrite = [];
		defer free(left);
		for (let i = 0z; i < len(t.rules); i += 1) {
			const g = gain(&t.rules[i], s.used[i]);
			append(gains, g)!;
			if (g > floor) append(left, t.rules[i])!;
		};
		const smaller = only(&t, left);
		if (len(left) == len(t.rules)) {
			if (highest(&t) <= LAST) {
				release(smaller);
				return t;
			};
			sort::sort(gains, size(i64), &cmp::i64s)!;
			const next = gains[len(gains) / 50];
			if (next > floor) floor = next;
		};
		release(t);
		t = smaller;
	};
};
