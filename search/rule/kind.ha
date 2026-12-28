// An instruction of the compiler, and what a stretch of them costs.
use search::machine;
use search::word;

// Instructions of the machine, of which only the last takes the value.
export type kind = struct {
	code: []machine::id,
	takes: machine::takes,
	live: machine::places, // what later code may still read
};

// An instruction in a window, and which of the window's instructions supplies its value, or -1.
export type bound = struct { id: machine::id, slot: i8 };

export type cost = struct { bytes: u32, instructions: u32, accesses: u32 };

export fn finish(k: kind) void = free(k.code);

export fn dup(k: kind) kind = kind { code = alloc(k.code...)!, takes = k.takes, live = k.live };

export fn last(k: *kind) *machine::ins = machine::get(k.code[len(k.code) - 1]);

export fn tail(k: *kind) machine::tail =
	if (len(k.code) == 0) machine::tail::NOTHING else last(k).tail;

export fn halts(k: *kind) bool = {
	if (len(k.code) == 0) return false;
	const op = last(k).op;
	return op == machine::op::JMP || op == machine::op::RET;
};

export fn bytes(k: *kind, out: *[]u8) void = {
	for (let id .. k.code) {
		append(out, machine::bytes(machine::get(id))...)!;
	};
};

export fn bind(kinds: []kind, out: *[]bound) void = {
	*out = out[..0];
	for (let n = 0z; n < len(kinds); n += 1) {
		for (let id .. kinds[n].code) {
			const slot = if (machine::get(id).tail != machine::tail::NOTHING) n: i8 else -1i8;
			append(out, bound { id = id, slot = slot })!;
		};
	};
};

export fn of(i: *machine::ins) cost = cost {
	bytes = machine::size_of(i),
	instructions = i.count,
	accesses = i.touch,
};

export fn plus(a: cost, b: cost) cost = cost {
	bytes = a.bytes + b.bytes,
	instructions = a.instructions + b.instructions,
	accesses = a.accesses + b.accesses,
};

export fn minus(a: cost, b: cost) cost = cost {
	bytes = a.bytes - b.bytes,
	instructions = a.instructions - b.instructions,
	accesses = a.accesses - b.accesses,
};

export fn total(code: []bound) cost = {
	let sum = cost { ... };
	for (let b .. code) {
		sum = plus(sum, of(machine::get(b.id)));
	};
	return sum;
};

export fn sum(c: cost) u32 = c.bytes + c.instructions + c.accesses;

export fn within(c: cost, most: cost) bool =
	c.bytes <= most.bytes && c.instructions <= most.instructions && c.accesses <= most.accesses;

export fn equal(a: cost, b: cost) bool =
	a.bytes == b.bytes && a.instructions == b.instructions && a.accesses == b.accesses;

// The state after the instructions, or false when the model does not cover one of them.
export fn run(
	d: *word::domain,
	j: *machine::journal,
	s: *machine::state,
	code: []bound,
	values: []u64,
) bool = {
	for (let b .. code) {
		if (!machine::step(d, j, s, machine::get(b.id), b.slot, values)) return false;
		switch (s.ctl) {
		case machine::flow::JUMP, machine::flow::RET => return true;
		case machine::flow::BRANCH =>
			if (!d.symbolic && s.taken != 0) return true;
		case machine::flow::ON => void;
		};
	};
	return true;
};
