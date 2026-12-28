// The states a candidate is tried on, drawn as the Python search draws them.
use search::machine;
use search::mersenne;
use search::mersenne::{between, choose, under};
use search::rule;

def TRIALS = 24z;

type trial = struct { start: machine::state, values: [4]u64 };

fn drawn(r: *mersenne::source) u64 = {
	const whole = mersenne::bits(r, 64);
	const half = mersenne::bits(r, 31);
	const small = between(r, 0, 200): u64;
	const huge = ~0u64 - between(r, 0, 200): u64;
	return choose(r, [whole, half, small, huge]);
};

fn begin(r: *mersenne::source) machine::state = {
	const sp = 0x7FFF00000000 + 8 * between(r, 0, 999): u64;
	const a = drawn(r);
	const c = drawn(r);
	let s = machine::start(a, c, sp, sp + 8 * 40, 0);
	s.compared = true;
	s.left = drawn(r);
	s.right = drawn(r);
	return s;
};

fn value(r: *mersenne::source, takes: machine::takes, short: bool) u64 = {
	switch (takes) {
	case machine::takes::FRAME =>
		if (!short) return (-8 * between(r, 17, 28)): u64;
		const local = (-8 * between(r, 1, 16)): u64;
		const param = (8 * between(r, 2, 15)): u64;
		return choose(r, [local, param]);
	case machine::takes::DROP, machine::takes::RESERVE =>
		return (8 * (if (short) between(r, 1, 15) else between(r, 16, 90))): u64;
	case machine::takes::REG => return under(r, machine::REGISTERS);
	case machine::takes::WIDE => return mersenne::bits(r, 64);
	case machine::takes::OFF =>
		if (short) return choose(r, [-8i64: u64, 1, 8, 16, 24, 40, 64, -16i64: u64]);
		return choose(r, [-4096i64: u64, 136, 256, 1024, 40000]);
	case machine::takes::NONE, machine::takes::IMM, machine::takes::ABS, machine::takes::JUMP =>
		if (short) {
			const any = between(r, 0, 127): u64;
			return choose(r, [1, 2, 3, 8, 63, 64, 127, any]);
		};
		const large = between(r, 128, (1 << 31) - 1): u64;
		const address = 0x401000 + between(r, 0, 4096): u64;
		return choose(r, [large, (1 << 31) - 1, address]);
	};
};

fn values(r: *mersenne::source, kinds: []rule::kind, guards: []rule::guard) [4]u64 = {
	let out: [4]u64 = [0...];
	for (let n = 0z; n < len(kinds); n += 1) {
		const short = mersenne::coin(r);
		switch (guards[n]) {
		case rule::guard::SAME => out[n] = out[n - 1];
		case rule::guard::ZERO => out[n] = 0;
		case rule::guard::ANY => out[n] = value(r, kinds[n].takes, short);
		};
	};
	return out;
};

fn trials(kinds: []rule::kind, guards: []rule::guard) [TRIALS]trial = {
	let r = mersenne::seeded(7);
	let out: [TRIALS]trial = [trial { start = machine::start(0, 0, 0, 0, 0), ... }...];
	for (let t &.. out) {
		t.start = begin(&r);
		t.values = values(&r, kinds, guards);
	};
	// The first one tells states apart, so nothing in it is small by chance.
	out[0].start.a = mersenne::bits(&r, 64);
	out[0].start.c = mersenne::bits(&r, 64);
	out[0].start.left = mersenne::bits(&r, 64);
	out[0].start.right = mersenne::bits(&r, 64);
	return out;
};
