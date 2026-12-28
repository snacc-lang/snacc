// What a hunt found, and how it travels between processes.
use search::machine;

// What the value of an instruction has to be for a rule, numbered as x86.sn reads them. 1 asks for one byte.
export type guard = enum u8 { ANY = 0, ZERO = 2, SAME = 3 };

export type part = struct {
	kind: kind,
	pick: u8, // the instruction of the window whose value it takes
};

export type find = struct {
	guards: []guard,
	parts: []part,
	saved: cost,
};

export fn discard(f: find) void = {
	free(f.guards);
	for (let p .. f.parts) finish(p.kind);
	free(f.parts);
};

export fn pack_kind(out: *[]u64, k: *kind) void = {
	append(out, [k.takes: u64, k.live: u64, len(k.code): u64]...)!;
	for (let id .. k.code) append(out, id: u64)!;
};

fn unpack_kind(in: *[]u64) kind = {
	let k = kind {
		takes = take(in): machine::takes,
		live = take(in): machine::places,
		...
	};
	const n = take(in): size;
	for (let i = 0z; i < n; i += 1) append(k.code, take(in): machine::id)!;
	return k;
};

fn take(in: *[]u64) u64 = {
	const w = in[0];
	*in = in[1..];
	return w;
};

export fn pack(out: *[]u64, finds: []find) void = {
	append(out, len(finds): u64)!;
	for (let f &.. finds) {
		append(out, len(f.guards): u64)!;
		for (let g .. f.guards) append(out, g: u64)!;
		append(out, len(f.parts): u64)!;
		for (let p &.. f.parts) {
			append(out, p.pick: u64)!;
			pack_kind(out, &p.kind);
		};
		append(out, [f.saved.bytes: u64, f.saved.instructions: u64, f.saved.accesses: u64]...)!;
	};
};

export fn unpack(words: []u64) []find = {
	let in = words;
	let finds: []find = [];
	const n = take(&in): size;
	for (let i = 0z; i < n; i += 1) {
		let f = find { ... };
		const guards = take(&in): size;
		for (let g = 0z; g < guards; g += 1) append(f.guards, take(&in): guard)!;
		const parts = take(&in): size;
		for (let p = 0z; p < parts; p += 1) {
			const pick = take(&in): u8;
			append(f.parts, part { pick = pick, kind = unpack_kind(&in) })!;
		};
		f.saved.bytes = take(&in): u32;
		f.saved.instructions = take(&in): u32;
		f.saved.accesses = take(&in): u32;
		append(finds, f)!;
	};
	return finds;
};
