use math;

fn bit(b: bool) u64 = if (b) 1 else 0;

fn scramble(y: u64) u64 = {
	let x = y * 0x9E3779B97F4A7C15;
	x = (x ^ (x >> 29)) * 0xBF58476D1CE4E5B9;
	return x ^ (x >> 32);
};

// A fixed scramble of a + b, as a sum of 65 bits: Python's numbers do not wrap before the first shift.
export fn mix(a: u64, b: u64 = 0) u64 = {
	const sum = a + b;
	const carry: u64 = if (sum < a) 1 << 33 else 0;
	return scramble(sum ^ (sum >> 31) ^ carry);
};

// What concrete memory holds where nothing was written.
export fn background(at: u64) u64 = mix(at, 12345);

// Memory is made of aligned words. The prover asks for that alignment wherever the two could differ.
export fn load(d: *domain, memory: u64, at: u64) u64 = {
	const at = at & ~7u64;
	for (let m = memory; m != 0) {
		const w = &d.writes[m - 1];
		if (w.at == at) {
			return w.value;
		};
		m = w.older;
	};
	return background(at);
};

// Not math::checked::muli64, which calls a product of exactly -2^63 an overflow.
fn too_large(a: i64, b: i64) bool = {
	const (high, low) = math::mulu64(math::absi64(a), math::absi64(b));
	const most: u64 = if ((a < 0) != (b < 0)) 1 << 63 else (1 << 63) - 1;
	return high != 0 || low > most;
};

fn eval(d: *domain, by: prim, a: u64, b: u64, c: u64) u64 = {
	switch (by) {
	case prim::ADD => return a + b;
	case prim::SUB => return a - b;
	case prim::MUL => return a * b;
	case prim::AND => return a & b;
	case prim::OR => return a | b;
	case prim::XOR => return a ^ b;
	case prim::NOT => return ~a;
	case prim::SHL => return a << (b & 63);
	case prim::LSHR => return a >> (b & 63);
	case prim::EQ => return bit(a == b);
	case prim::SLT => return bit((a: i64) < (b: i64));
	case prim::ULT => return bit(a < b);
	case prim::INVERT => return a ^ 1;
	case prim::EITHER => return a | b;
	case prim::PICK => return if (a != 0) b else c;
	case prim::SEXT8 => return (a: u8: i8): i64: u64;
	case prim::SEXT32 => return (a: u32: i32): i64: u64;
	case prim::ZEXT32 => return a: u32: u64;
	case prim::MULO => return bit(too_large(a: i64, b: i64));
	case prim::QUO => return mix(a ^ mix(b));
	case prim::REM => return mix(a ^ mix(b, 1));
	case prim::LOAD => return load(d, a, b);
	case prim::STORE =>
		append(d.writes, write { older = a, at = b & ~7u64, value = c })!;
		return len(d.writes);
	};
};
