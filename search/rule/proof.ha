// When are two stretches of instructions the same to whatever runs after them?
use search::machine;
use search::machine::{places, state, flow};
use search::prover;
use search::word;
use search::word::{prim, unknown};

export type question = struct {
	terms: word::domain,
	assume: []u64,
	goals: []u64,
	old: machine::journal,
	new: machine::journal,
};

export fn empty() question = question {
	terms = word::domain { symbolic = true, ... },
	old = machine::journal { recording = true, ... },
	new = machine::journal { recording = true, ... },
	...
};

export fn release(q: *question) void = {
	word::finish(&q.terms);
	free(q.assume);
	free(q.goals);
	machine::finish(&q.old);
	machine::finish(&q.new);
};

fn reset(q: *question) void = {
	word::reset(&q.terms);
	q.assume = q.assume[..0];
	q.goals = q.goals[..0];
	for (let j .. [&q.old, &q.new]) {
		j.divisions = j.divisions[..0];
		j.accesses = j.accesses[..0];
	};
};

fn lit(q: *question, v: u64) u64 = word::lit(&q.terms, v);
fn node(q: *question, by: prim, a: u64, b: u64 = 0) u64 = word::apply(&q.terms, by, a, b);
fn eq(q: *question, a: u64, b: u64) u64 = node(q, prim::EQ, a, b);
fn not(q: *question, a: u64) u64 = node(q, prim::INVERT, a);
fn ult(q: *question, a: u64, b: u64) u64 = node(q, prim::ULT, a, b);
fn uge(q: *question, a: u64, b: u64) u64 = not(q, ult(q, a, b));
fn ule(q: *question, a: u64, b: u64) u64 = not(q, ult(q, b, a));
fn aligned(q: *question, a: u64) u64 = eq(q, node(q, prim::AND, a, lit(q, 7)), lit(q, 0));
fn assume(q: *question, p: u64) void = append(q.assume, p)!;
fn goal(q: *question, p: u64) void = append(q.goals, p)!;

// What holds of the value of an instruction, by its kind.
fn value(q: *question, k: *kind, v: u64, sp: u64, bp: u64, pops: u64) void = {
	switch (k.takes) {
	case machine::takes::IMM, machine::takes::ABS =>
		assume(q, not(q, node(q, prim::SLT, v, lit(q, 0))));
		assume(q, node(q, prim::SLT, v, lit(q, 1 << 31)));
	case machine::takes::REG => assume(q, ult(q, v, lit(q, machine::REGISTERS)));
	case machine::takes::OFF => assume(q, eq(q, v, node(q, prim::SEXT32, v)));
	case machine::takes::DROP, machine::takes::RESERVE =>
		assume(q, not(q, node(q, prim::SLT, v, lit(q, 8))));
		assume(q, node(q, prim::SLT, v, lit(q, 1 << 20)));
		assume(q, aligned(q, v));
	case machine::takes::FRAME =>
		// Locals and parameters lie above every temporary the window touches.
		assume(q, eq(q, v, node(q, prim::SEXT32, v)));
		assume(q, aligned(q, v));
		assume(q, uge(q, node(q, prim::ADD, bp, v), node(q, prim::ADD, sp, lit(q, 8 * pops))));
		assume(q, ule(q, node(q, prim::ADD, bp, v), lit(q, 1 << 48)));
	case machine::takes::NONE, machine::takes::WIDE, machine::takes::JUMP => void;
	};
};

// The run of the graph goes on past a branch, so code behind one would count as run when it is jumped over.
fn jumps_early(code: []bound) bool = {
	for (let i = 0z; i + 1 < len(code); i += 1) {
		if (machine::get(code[i].id).op == machine::op::J) return true;
	};
	return false;
};

// Writes down what has to hold. False when the two differ in a way that needs no prover.
export fn ask(
	q: *question,
	kinds: []kind,
	guards: []guard,
	old: []bound,
	new: []bound,
	live: places,
) bool = {
	reset(q);
	if (jumps_early(old) || jumps_early(new)) return false;
	const d = &q.terms;
	const a = word::leaf(d, unknown::A);
	const c = word::leaf(d, unknown::C);
	const sp = word::leaf(d, unknown::SP);
	const bp = word::leaf(d, unknown::BP);
	let begin = machine::start(a, c, sp, bp, word::leaf(d, unknown::MEMORY));
	begin.compared = true;
	begin.left = word::leaf(d, unknown::F);
	begin.right = word::leaf(d, unknown::G);

	assume(q, aligned(q, sp));
	assume(q, aligned(q, bp));
	assume(q, uge(q, sp, lit(q, 1 << 33)));
	assume(q, ule(q, sp, bp));
	assume(q, ule(q, bp, lit(q, 1 << 47)));
	assume(q, ule(q, node(q, prim::SUB, bp, sp), lit(q, 1 << 40)));
	let pops = 0u64;
	for (let b .. old) {
		const o = machine::get(b.id).op;
		if (o == machine::op::POP || o == machine::op::POPM) pops += 1;
	};
	let values: [4]u64 = [0...];
	for (let n = 0z; n < len(kinds); n += 1) {
		const v = word::leaf(d, (unknown::V0 + n: u8): unknown);
		values[n] = v;
		if (guards[n] == guard::ZERO) assume(q, eq(q, v, lit(q, 0)));
		if (guards[n] == guard::SAME) assume(q, eq(q, v, values[n - 1]));
		value(q, &kinds[n], v, sp, bp, pops);
	};

	let x = begin, y = begin;
	if (!run(d, &q.old, &x, old, values) || !run(d, &q.new, &y, new, values)) return false;
	if ((x.ctl == flow::ON) != (y.ctl == flow::ON) || x.divided != y.divided) return false;
	const ret = machine::returned(&x);
	const under = node(q, prim::SUB, sp, lit(q, BELOW));
	// What the old code does is known to be right: whole words are aligned, and no pointer goes under the stack.
	for (let each .. q.old.accesses) {
		assume(q, ult(q, each.at, lit(q, machine::FILE)));
		if (each.whole) assume(q, aligned(q, each.at));
		match (each.under) {
		case void => void;
		case let low: u64 =>
			assume(q, node(q, prim::EITHER, uge(q, each.at, low), ult(q, each.at, under)));
		};
	};
	for (let each .. q.new.accesses) {
		if (each.whole) goal(q, aligned(q, each.at));
	};
	for (let each .. q.new.accesses) {
		goal(q, ult(q, each.at, lit(q, machine::FILE)));
	};
	divisions(q, &x, &y);
	if (x.ctl != flow::ON) {
		if (x.slot != y.slot || ret != machine::returned(&y)) return false;
		if (!ret) {
			goal(q, if (x.ctl == flow::JUMP && y.ctl == flow::JUMP) word::always(d)
				else eq(q, x.taken, y.taken));
		};
	};
	if (has(live, places::A) || ret) goal(q, eq(q, x.a, y.a));
	if (has(live, places::C)) goal(q, eq(q, x.c, y.c));
	if (has(live, places::F)) {
		if (!x.compared && !x.sum || x.compared && !y.compared || x.sum && !y.sum) return false;
		if (x.compared) {
			for (let cc .. compared) {
				const u = machine::holds(d, cc, &x) as u64;
				goal(q, eq(q, u, machine::holds(d, cc, &y) as u64));
			};
		};
		if (x.sum) goal(q, eq(q, x.overflowed, y.overflowed));
	};
	if (!ret) goal(q, eq(q, x.sp, y.sp));
	const k = word::leaf(d, unknown::K);
	const floor = if (ret) bp else x.sp;
	assume(q, aligned(q, k));
	assume(q, node(q, prim::EITHER, uge(q, k, floor), ult(q, k, under)));
	goal(q, eq(q, node(q, prim::LOAD, x.memory, k), node(q, prim::LOAD, y.memory, k)));
	return true;
};

// Both divide the same numbers in the same order.
fn divisions(q: *question, x: *state, y: *state) void = {
	let pairs: []u64 = [];
	defer free(pairs);
	let p = x.divisions, r = y.divisions;
	for (p != 0) {
		const u = &q.old.divisions[p - 1], v = &q.new.divisions[r - 1];
		insert(pairs[0], [u.a, v.a, u.c, v.c]...)!;
		p = u.older;
		r = v.older;
	};
	for (let i = 0z; i < len(pairs); i += 2) {
		goal(q, eq(q, pairs[i], pairs[i + 1]));
	};
};

export fn prove(
	p: *prover::prover,
	q: *question,
	kinds: []kind,
	guards: []guard,
	old: []bound,
	new: []bound,
	live: places,
) bool = ask(q, kinds, guards, old, new, live)
	&& prover::check(p, q.terms.graph, q.assume, q.goals) == prover::verdict::PROVEN;
