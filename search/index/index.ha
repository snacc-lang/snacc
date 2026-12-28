// A set of word sequences that numbers its members in the order they first arrived.

export type index = struct {
	slots: []u32, // member + 1, or 0
	words: []u64,
	starts: []size,
};

export fn finish(x: *index) void = {
	free(x.slots);
	free(x.words);
	free(x.starts);
};

export fn clear(x: *index) void = {
	for (let s &.. x.slots) *s = 0;
	x.words = x.words[..0];
	x.starts = x.starts[..0];
};

export fn count(x: *index) size = len(x.starts);

export fn get(x: *index, member: size) []u64 = {
	const end = if (member + 1 < len(x.starts)) x.starts[member + 1] else len(x.words);
	return x.words[x.starts[member]..end];
};

fn hash(key: []u64) u64 = {
	let h = 0xCBF29CE484222325u64;
	for (let w .. key) {
		h = (h ^ w) * 0x100000001B3;
		h ^= h >> 29;
	};
	return h;
};

fn same(a: []u64, b: []u64) bool = {
	if (len(a) != len(b)) return false;
	for (let i = 0z; i < len(a); i += 1) {
		if (a[i] != b[i]) return false;
	};
	return true;
};

// Where the key is, or where it would go.
fn probe(x: *index, key: []u64) size = {
	const mask = len(x.slots) - 1;
	let i = hash(key): size & mask;
	for (x.slots[i] != 0 && !same(get(x, x.slots[i] - 1), key)) {
		i = (i + 1) & mask;
	};
	return i;
};

fn grow(x: *index) void = {
	const more = if (len(x.slots) == 0) 1024z else len(x.slots) * 2;
	free(x.slots);
	x.slots = alloc([0u32...], more)!;
	for (let m = 0z; m < count(x); m += 1) {
		x.slots[probe(x, get(x, m))] = m: u32 + 1;
	};
};

// The number of the key, and whether it is new.
export fn add(x: *index, key: []u64) (size, bool) = {
	if (2 * (count(x) + 1) > len(x.slots)) grow(x);
	const i = probe(x, key);
	if (x.slots[i] != 0) return (x.slots[i] - 1: size, false);
	append(x.starts, len(x.words))!;
	append(x.words, key...)!;
	x.slots[i] = count(x): u32;
	return (count(x) - 1, true);
};

export fn find(x: *index, key: []u64) (size | void) = {
	if (len(x.slots) == 0) return;
	const i = probe(x, key);
	if (x.slots[i] != 0) return x.slots[i] - 1: size;
};
