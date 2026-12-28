use search::machine;
use search::rule;

fn bare(code: []u8) machine::id = {
	for (let i .. machine::plain()) {
		const got = machine::bytes(machine::get(i));
		if (len(got) != len(code)) continue;
		let same = true;
		for (let k = 0z; k < len(code); k += 1) same &&= got[k] == code[k];
		if (same) return i;
	};
	abort("no such instruction");
};

// push [rax] / pop rcx is a load.
@test fn a_push_and_a_pop_are_found_to_be_a_load() void = {
	let h = new();
	defer finish(&h);
	const one = [bare([0xFF, 0x30])];
	const other = [bare([0x59])];
	const push = rule::kind { code = one, takes = machine::takes::NONE, live = machine::places::NONE };
	const pop = rule::kind { code = other, takes = machine::takes::NONE, live = machine::places::A | machine::places::C };
	const finds = hunt(&h, [push, pop]);
	defer {
		for (let f .. finds) rule::discard(f);
		free(finds);
	};
	assert(len(finds) > 0);
	assert(finds[0].saved.accesses == 2);
};
