// MT19937 as Python's `random.Random(seed)` draws from it, so that both searches test the same states.

def N = 624z;
def M = 397z;

export type source = struct { state: [N]u32, next: size };

export fn seeded(seed: u32) source = {
	let r = source { state = [0...], next = N };
	let s = &r.state;
	s[0] = 19650218;
	for (let i = 1z; i < N; i += 1) {
		s[i] = 1812433253 * (s[i - 1] ^ (s[i - 1] >> 30)) + i: u32;
	};
	// init_by_array with the one word of the seed.
	let i = 1z;
	for (let k = 0z; k < N; k += 1) {
		s[i] = (s[i] ^ ((s[i - 1] ^ (s[i - 1] >> 30)) * 1664525)) + seed;
		i += 1;
		if (i >= N) {
			s[0] = s[N - 1];
			i = 1;
		};
	};
	for (let k = 0z; k < N - 1; k += 1) {
		s[i] = (s[i] ^ ((s[i - 1] ^ (s[i - 1] >> 30)) * 1566083941)) - i: u32;
		i += 1;
		if (i >= N) {
			s[0] = s[N - 1];
			i = 1;
		};
	};
	s[0] = 0x80000000;
	return r;
};

fn word(r: *source) u32 = {
	if (r.next >= N) {
		for (let k = 0z; k < N; k += 1) {
			const y = (r.state[k] & 0x80000000) | (r.state[(k + 1) % N] & 0x7FFFFFFF);
			const flip: u32 = if (y & 1 == 1) 0x9908B0DF else 0;
			r.state[k] = r.state[(k + M) % N] ^ (y >> 1) ^ flip;
		};
		r.next = 0;
	};
	let y = r.state[r.next];
	r.next += 1;
	y ^= y >> 11;
	y ^= (y << 7) & 0x9D2C5680;
	y ^= (y << 15) & 0xEFC60000;
	return y ^ (y >> 18);
};

// getrandbits, for up to 64.
export fn bits(r: *source, count: uint) u64 = {
	if (count <= 32) return (word(r) >> (32 - count): u32): u64;
	const low = word(r): u64;
	const high = word(r) >> (64 - count): u32;
	return low | (high: u64 << 32);
};

// A number under n, which is not 0.
export fn under(r: *source, n: u64) u64 = {
	let width = 0u;
	for (let left = n; left != 0; left >>= 1) width += 1;
	let got = bits(r, width);
	for (got >= n) got = bits(r, width);
	return got;
};

// randint: both ends count.
export fn between(r: *source, low: i64, high: i64) i64 =
	low + under(r, (high - low + 1): u64): i64;

// Whether random() < 0.5: its highest bit is the highest of the first of its two words.
export fn coin(r: *source) bool = {
	const high = word(r);
	word(r);
	return high < 0x80000000;
};

export fn choose(r: *source, from: []u64) u64 = from[under(r, len(from)): size];
