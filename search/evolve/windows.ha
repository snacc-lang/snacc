// The most common stretches that a rule could replace.
use search::index;
use search::learned;
use search::machine;
use sort;

// Looked at in a round.
def WINDOWS = 1500z;

type common = struct { window: []u32, count: u64, order: size };

fn more(a: const *opaque, b: const *opaque) int = {
	const a = a: const *common, b = b: const *common;
	const x = a.count * len(a.window): u64, y = b.count * len(b.window): u64;
	if (x != y) return if (x > y) -1 else 1;
	return if (a.order < b.order) -1 else if (a.order > b.order) 1 else 0;
};

// By number: whether there is such an instruction, and whether it ends a window by branching away.
type known = struct { known: []bool, branches: []bool };

fn survey(t: *learned::table, most: u32) known = {
	let k = known {
		known = alloc([false...], most + 1: size)!,
		branches = alloc([false...], most + 1: size)!,
	};
	for (let e &.. t.kinds) {
		if (e.number > most) continue;
		k.known[e.number: size] = true;
		const code = e.kind.code;
		k.branches[e.number: size] = len(code) > 0 && machine::get(code[len(code) - 1]).op == machine::op::J;
	};
	return k;
};

fn windows(ops: []learned::op, t: *learned::table) []common = {
	let most = 0u32;
	for (let o .. ops) {
		if (o.kind > most) most = o.kind;
	};
	const k = survey(t, most);
	defer free(k.known);
	defer free(k.branches);

	let seen = index::index { ... };
	defer index::finish(&seen);
	let all: []common = [];
	let key: [4]u64 = [0...];
	for (let n = 1z; n <= 4; n += 1) {
		for (let i = 0z; i + n <= len(ops); i += 1) {
			let usable = true;
			for (let j = 0z; j < n; j += 1) {
				const kind = ops[i + j].kind: size;
				usable &&= k.known[kind] && (j + 1 == n || !k.branches[kind]);
				key[j] = kind: u64;
			};
			if (!usable) continue;
			const (member, new) = index::add(&seen, key[..n]);
			if (new) {
				let window: []u32 = [];
				for (let j = 0z; j < n; j += 1) append(window, ops[i + j].kind)!;
				append(all, common { window = window, count = 0, order = member })!;
			};
			all[member].count += 1;
		};
	};
	sort::sort(all, size(common), &more)!;
	let out: []common = [];
	for (let c .. all) {
		if (c.count > 3 && len(out) < WINDOWS) {
			append(out, c)!;
		} else {
			free(c.window);
		};
	};
	free(all);
	return out;
};
