use fmt;
use io;
use os;
use search::learned;
use search::machine;
use search::rule;

fn shown(t: *learned::table, number: u32) void = {
	const kind = learned::get(t, number) as *rule::kind;
	for (let i = 0z; i < len(kind.code); i += 1) {
		if (i > 0) fmt::print(" / ")!;
		machine::show(os::stdout, kind.code[i])!;
	};
};

fn report(t: *learned::table, ops: []learned::op, label: u32) void = {
	const settled = learned::settle(t, ops, label);
	defer learned::discard(settled);
	for (let i = 0z; i < len(t.rules); i += 1) {
		const r = &t.rules[i];
		fmt::printf("{:6} ", settled.used[i])!;
		for (let j = 0z; j < len(r.window); j += 1) {
			if (j > 0) fmt::print(" | ")!;
			shown(t, r.window[j]);
		};
		fmt::print(" (")!;
		for (let j = 0z; j < len(r.guards); j += 1) {
			if (j > 0) fmt::print(", ")!;
			fmt::print(r.guards[j]: u8)!;
		};
		fmt::print(")  ==>  ")!;
		for (let j = 0z; j < len(r.out); j += 1) {
			if (j > 0) fmt::print(" | ")!;
			shown(t, r.out[j]);
			fmt::printf("<{}>", r.picks[j])!;
		};
		fmt::println()!;
	};
};
