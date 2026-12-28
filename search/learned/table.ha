// What has been learned so far. A later rule is tried before an earlier one, as in x86.sn.
use search::index;
use search::machine;
use search::rule;

// The highest number of a learned instruction: each has to fit in a byte.
export def LAST: u32 = 255;

export type entry = struct { number: u32, kind: rule::kind };

export type rewrite = struct {
	window: []u32,
	guards: []rule::guard,
	out: []u32,
	picks: []u8, // which instruction's value each of them takes
	saved: rule::cost,
};

export type table = struct {
	first: u32, // the number of the first learned instruction
	kinds: []entry, // in the order they came
	rules: []rewrite,
};

// A find, on a window of the compiler's instructions.
export type offer = struct { window: []u32, find: *rule::find };

// Lists are new, what is in them is shared and never changed.
export fn copy(t: *table) table = table {
	first = t.first,
	kinds = alloc(t.kinds...)!,
	rules = alloc(t.rules...)!,
};

export fn release(t: table) void = {
	free(t.kinds);
	free(t.rules);
};

export fn get(t: *table, number: u32) (*rule::kind | void) = {
	for (let e &.. t.kinds) {
		if (e.number == number) return &e.kind;
	};
};

export fn highest(t: *table) u32 = {
	let n = 0u32;
	for (let e .. t.kinds) {
		if (e.number > n) n = e.number;
	};
	return n;
};

fn fresh(t: *table) u32 = {
	const n = highest(t);
	return if (n + 1 > t.first) n + 1 else t.first;
};

fn bytes_alike(a: *rule::kind, b: *rule::kind) bool = {
	let x: []u8 = [], y: []u8 = [];
	defer free(x);
	defer free(y);
	rule::bytes(a, &x);
	rule::bytes(b, &y);
	if (len(x) != len(y)) return false;
	for (let i = 0z; i < len(x); i += 1) {
		if (x[i] != y[i]) return false;
	};
	return true;
};

fn count_of(live: machine::places) u32 = {
	let n = 0u32;
	for (let left = live: u8; left != 0; left >>= 1) n += left & 1;
	return n;
};

// An existing instruction with the same bytes that promises later code at least as much, else a new one.
export fn number(t: *table, kind: *rule::kind) u32 = {
	let best: (void | u32) = void;
	let least = 0u32;
	for (let e &.. t.kinds) {
		if (e.kind.takes != kind.takes || e.kind.live & kind.live != kind.live
				|| rule::tail(&e.kind) != rule::tail(kind) || !bytes_alike(&e.kind, kind)) continue;
		if (best is void || count_of(e.kind.live) < least) {
			best = e.number;
			least = count_of(e.kind.live);
		};
	};
	match (best) {
	case let n: u32 => return n;
	case void =>
		const n = fresh(t);
		append(t.kinds, entry { number = n, kind = rule::dup(*kind) })!;
		return n;
	};
};

fn known_key(window: []u32, guards: []rule::guard, out: *[]u64) void = {
	*out = out[..0];
	append(out, len(window): u64)!;
	for (let w .. window) append(out, w: u64)!;
	for (let g .. guards) append(out, g: u64)!;
};

// The table with these finds as well, which come with the best first. Of several for one window that one counts.
// It stands last, and so is tried first.
export fn learn(old: *table, offers: []offer) table = {
	let t = copy(old);
	let known = index::index { ... };
	defer index::finish(&known);
	let key: []u64 = [];
	defer free(key);
	for (let r .. t.rules) {
		known_key(r.window, r.guards, &key);
		index::add(&known, key);
	};
	let best: []*offer = [];
	defer free(best);
	for (let o &.. offers) {
		known_key(o.window, o.find.guards, &key);
		if (index::add(&known, key).1) append(best, o)!;
	};
	for (let i = len(best); i > 0; i -= 1) {
		const o = best[i - 1];
		let r = rewrite {
			window = alloc(o.window...)!,
			guards = alloc(o.find.guards...)!,
			saved = o.find.saved,
			...
		};
		for (let p &.. o.find.parts) {
			append(r.out, number(&t, &p.kind))!;
			append(r.picks, p.pick)!;
		};
		append(t.rules, r)!;
	};
	return t;
};

// The same with these rules alone, and with numbers for nothing else.
export fn only(old: *table, rules: []rewrite) table = {
	let t = table { first = old.first, ... };
	let renamed: [](u32, u32) = [];
	defer free(renamed);
	for (let e .. old.kinds) {
		if (e.number >= old.first) continue;
		append(t.kinds, e)!;
		append(renamed, (e.number, e.number))!;
	};
	for (let r .. rules) {
		let out: []u32 = alloc(r.out...)!;
		let window: []u32 = alloc(r.window...)!;
		for (let list .. [out, window]) {
			for (let n &.. list) {
				let new: (void | u32) = void;
				for (let pair .. renamed) {
					if (pair.0 == *n) new = pair.1;
				};
				match (new) {
				case let m: u32 => *n = m;
				case void =>
					const m = fresh(&t);
					append(t.kinds, entry { number = m, kind = *(get(old, *n) as *rule::kind) })!;
					append(renamed, (*n, m))!;
					*n = m;
				};
			};
		};
		append(t.rules, rewrite {
			window = window,
			out = out,
			guards = r.guards,
			picks = r.picks,
			saved = r.saved,
		})!;
	};
	return t;
};
