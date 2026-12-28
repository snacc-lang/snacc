use search::word;

fn find(o: op, code: []u8) id = {
	for (let i .. plain()) {
		const got = bytes(get(i));
		if (get(i).op != o || len(got) != len(code)) continue;
		let same = true;
		for (let k = 0z; k < len(code); k += 1) same &&= got[k] == code[k];
		if (same) return i;
	};
	abort("no such instruction");
};

fn after(s: *state, code: []id) bool = {
	let d = word::domain { ... };
	defer word::finish(&d);
	let j = journal { ... };
	defer finish(&j);
	for (let i .. code) {
		if (!step(&d, &j, s, get(i), -1, [])) return false;
	};
	return true;
};

@test fn a_push_and_a_pop_move_a_word() void = {
	let s = start(7, 0, 0x1000, 0x2000, 0);
	assert(after(&s, [find(op::PUSH, [0x50]), find(op::POP, [0x59])]));
	assert(s.c == 7 && s.sp == 0x1000);
};

@test fn a_subtraction_compares_and_may_overflow() void = {
	let s = start(1 << 63, 1, 0x1000, 0x2000, 0);
	assert(after(&s, [find(op::SUB, [0x48, 0x29, 0xC8])]));
	assert(s.a == (1 << 63) - 1);
	assert(s.sum && s.overflowed == 1 && s.compared);
};

@test fn flags_that_are_unknown_cannot_be_asked() void = {
	let s = start(1, 2, 0x1000, 0x2000, 0);
	const set = find(op::SET, [0x0F, 0x94, 0xC0, 0x0F, 0xB6, 0xC0]);
	assert(!after(&s, [set]));
	assert(after(&s, [find(op::CMP, [0x48, 0x39, 0xC8]), set]));
	assert(s.a == 0);
};
