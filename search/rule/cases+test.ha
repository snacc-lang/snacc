use search::machine;
use search::machine::{op, places, takes};
use search::prover;

fn bare(o: op, code: []u8) machine::id = {
	for (let i .. machine::plain()) {
		if (machine::get(i).op == o && alike(machine::bytes(machine::get(i)), code)) return i;
	};
	abort("no such instruction");
};

fn jump(cc: machine::condition) machine::id = {
	for (let i .. machine::valued(takes::JUMP)) {
		if (machine::get(i).cc == cc && machine::get(i).op == op::J) return i;
	};
	abort("no such jump");
};

fn alike(a: []u8, b: []u8) bool = {
	if (len(a) != len(b)) return false;
	for (let i = 0z; i < len(a); i += 1) {
		if (a[i] != b[i]) return false;
	};
	return true;
};

// Whether the prover takes `new` for the window of these instructions, after which a is read.
fn proves(kinds: []kind, new: []bound) bool = {
	let p = prover::new(4000);
	defer prover::finish(&p);
	let q = empty();
	defer release(&q);
	let old: []bound = [];
	defer free(old);
	bind(kinds, &old);
	const guards: [4]guard = [guard::ANY...];
	return prove(&p, &q, kinds, guards[..len(kinds)], old, new, kinds[len(kinds) - 1].live);
};

fn at(i: machine::id) bound = bound { id = i, slot = -1 };

@test fn a_right_rule_is_proven_and_a_wrong_one_is_refused() void = {
	const push = [bare(op::PUSH, [0x50])];
	const pop = [bare(op::POP, [0x59])];
	const window = [
		kind { code = push, takes = takes::NONE, live = places::NONE },
		kind { code = pop, takes = takes::NONE, live = places::A | places::C },
	];
	// push rax / pop rcx is mov rcx, rax, and not the other way round.
	assert(proves(window, [at(bare(op::MOV, [0x48, 0x89, 0xC1]))]));
	assert(!proves(window, [at(bare(op::MOV, [0x48, 0x89, 0xC8]))]));
	assert(!proves(window, [at(bare(op::ZERO, [0x31, 0xC9]))]));
};

@test fn code_behind_a_branch_is_refused() void = {
	// The graph would run the move although the jump passes over it, and so would call these equal.
	const move = [bare(op::MOV, [0x48, 0x89, 0xC1])];
	const test_ = [bare(op::TEST, [0x48, 0x85, 0xC0])];
	const branch = [jump(machine::condition::E)];
	const window = [
		kind { code = move, takes = takes::NONE, live = places::A | places::C },
		kind { code = test_, takes = takes::NONE, live = places::A | places::C },
		kind { code = branch, takes = takes::JUMP, live = places::A | places::C },
	];
	const taken = bound { id = branch[0], slot = 2 };
	assert(proves(window, [at(move[0]), at(test_[0]), taken]));
	assert(!proves(window, [at(test_[0]), taken, at(move[0])]));
};

@test fn a_third_part_does_not_fit_one_rule() void = {
	const move = [bare(op::MOV, [0x48, 0x89, 0xC1])];
	let code: []bound = [];
	defer free(code);
	const j = bound { id = jump(machine::condition::E), slot = 0 };
	append(code, [j, j, j]...)!;
	const takes_jump = [kind { code = move, takes = takes::JUMP, live = places::A }];
	assert(split(code, takes_jump, places::A) is void);
};
