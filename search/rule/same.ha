// What later code can see of two concrete states.
use search::machine;
use search::machine::{places, state, flow};
use search::word;

// How far under the stack a window may have written. Nothing else lives there.
export def BELOW: u64 = 4096;

fn control(s: *state) (u8, u64, i8) = {
	switch (s.ctl) {
	case flow::ON => return (0, 0, 0);
	case flow::JUMP, flow::BRANCH => return (1, s.taken, s.slot);
	case flow::RET => return (2, 0, 0);
	};
};

fn moved(x: *state, y: *state) bool = {
	const a = control(x), b = control(y);
	return a.0 != b.0 || a.1 != b.1 || a.2 != b.2;
};

fn divided_alike(j: *machine::journal, x: *state, y: *state) bool = {
	if (x.divided != y.divided) return false;
	let p = x.divisions, q = y.divisions;
	for (p != q) {
		const u = &j.divisions[p - 1], v = &j.divisions[q - 1];
		if (u.a != v.a || u.c != v.c) return false;
		p = u.older;
		q = v.older;
	};
	return true;
};

fn has(set: places, one: places) bool = set & one != 0;

const compared: [3]machine::condition = [machine::condition::E, machine::condition::L, machine::condition::B];

export fn same(d: *word::domain, j: *machine::journal, x: *state, y: *state, live: places) bool = {
	if (moved(x, y) || !divided_alike(j, x, y)) return false;
	const ret = machine::returned(x);
	if ((has(live, places::A) || ret) && x.a != y.a) return false;
	if (!ret && x.sp != y.sp) return false;
	if (has(live, places::C) && x.c != y.c) return false;
	if (has(live, places::F)) {
		// What the old code left unknown nobody can rely on.
		if (!x.compared && !x.sum) return false;
		if (x.compared) {
			if (!y.compared) return false;
			for (let cc .. compared) {
				if (machine::holds(d, cc, x) as u64 != machine::holds(d, cc, y) as u64) return false;
			};
		};
		if (x.sum && (!y.sum || x.overflowed != y.overflowed)) return false;
	};
	const floor = if (ret) x.bp else x.sp;
	for (let side .. [x.memory, y.memory]) {
		for (let w = side; w != 0; w = d.writes[w - 1].older) {
			const at = d.writes[w - 1].at;
			if (seen(at, floor) && word::load(d, x.memory, at) != word::load(d, y.memory, at)) return false;
		};
	};
	return true;
};

// Whether a word of memory can matter later.
fn seen(at: u64, floor: u64) bool = at >= floor || floor >= BELOW && at < floor - BELOW;

// What an instruction can put right, or what still has to be.
export type wants = enum u8 { NONE = 0, A = 1, C = 2, SP = 4, MEMORY = 8, CONTROL = 16 };

export fn effects(i: *machine::ins) wants = {
	let out = wants::NONE;
	if (has(i.writes, places::A)) out |= wants::A;
	if (has(i.writes, places::C)) out |= wants::C;
	switch (i.op) {
	case machine::op::PUSH, machine::op::POPM => out |= wants::SP | wants::MEMORY;
	case machine::op::POP, machine::op::DROP, machine::op::RESERVE => out |= wants::SP;
	case machine::op::STORE, machine::op::STOREB => out |= wants::MEMORY;
	case machine::op::J, machine::op::JMP, machine::op::RET => out |= wants::CONTROL;
	case => void;
	};
	return out;
};

// What still has to be put right to get to the goal, and how many words of memory.
export fn lacking(
	d: *word::domain,
	s: *state,
	goal: *state,
	live: places,
	scratch: *[]u64,
) (wants, size) = {
	let out = wants::NONE;
	const ret = machine::returned(goal);
	if (moved(s, goal)) out |= wants::CONTROL;
	if ((has(live, places::A) || ret) && s.a != goal.a) out |= wants::A;
	if (has(live, places::C) && !ret && s.c != goal.c) out |= wants::C;
	if (!ret && s.sp != goal.sp) out |= wants::SP;
	const floor = if (ret) goal.bp else goal.sp;
	*scratch = scratch[..0];
	for (let side .. [s.memory, goal.memory]) {
		for (let w = side; w != 0; w = d.writes[w - 1].older) {
			const at = d.writes[w - 1].at;
			if (at < floor || holds_word(*scratch, at)) continue;
			if (word::load(d, s.memory, at) != word::load(d, goal.memory, at)) append(scratch, at)!;
		};
	};
	if (len(scratch) > 0) out |= wants::MEMORY;
	return (out, len(scratch));
};

fn holds_word(words: []u64, w: u64) bool = {
	for (let x .. words) {
		if (x == w) return true;
	};
	return false;
};

// Two states with the same key behave the same from here on.
export fn key(
	d: *word::domain,
	j: *machine::journal,
	s: *state,
	flags: bool,
	slots: u8,
	out: *[]u64,
) void = {
	*out = out[..0];
	const at = control(s);
	append(out, [s.a, s.c, s.sp, at.0: u64, at.1, at.2: u64, slots: u64, s.divided: u64]...)!;
	for (let p = s.divisions; p != 0; p = j.divisions[p - 1].older) {
		append(out, [j.divisions[p - 1].a, j.divisions[p - 1].c]...)!;
	};
	// The words that differ from what stood there, sorted by their address.
	const count = len(out);
	append(out, 0)!;
	for (let w = s.memory; w != 0; w = d.writes[w - 1].older) {
		const where = d.writes[w - 1].at;
		let i = count + 1;
		for (i < len(out) && out[i] < where) i += 2;
		if (i < len(out) && out[i] == where) continue;
		const value = word::load(d, s.memory, where);
		if (value == word::background(where)) continue;
		insert(out[i], [where, value]...)!;
		out[count] += 1;
	};
	if (flags) {
		append(out, [
			if (s.compared) 1u64 else 0u64,
			if (s.compared) s.left else 0u64,
			if (s.compared) s.right else 0u64,
			if (s.sum) 1u64 else 0u64,
			if (s.sum) s.overflowed else 0u64,
		]...)!;
	};
};
