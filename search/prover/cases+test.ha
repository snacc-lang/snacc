use search::word;
use search::word::{prim, unknown};
use search::mersenne;

// A value worth trying: anything, small, or near the edges.
fn any(r: *mersenne::source) u64 = {
	const near: [8]u64 = [0, 1, 63, 64, 1 << 31, 1 << 63, ~0u64, (1 << 63) - 1];
	switch (mersenne::under(r, 4)) {
	case 0 => return mersenne::bits(r, 64);
	case 1 => return mersenne::under(r, 200);
	case 2 => return ~0u64 - mersenne::under(r, 200);
	case => return near[mersenne::under(r, len(near)): size];
	};
};

// The graph says `expected` of this application of literals.
fn states(p: *prover, by: prim, args: [3]u64, wrong: u64) verdict = {
	let values = word::domain { ... };
	defer word::finish(&values);
	let terms = word::domain { symbolic = true, ... };
	defer word::finish(&terms);
	const x = if (by == prim::PICK) args[0] & 1 else args[0];
	const expected = word::apply(&values, by, x, args[1], args[2]) ^ wrong;
	let a = word::lit(&terms, x);
	if (by == prim::PICK || by == prim::INVERT || by == prim::EITHER) {
		a = word::apply(&terms, prim::EQ, a, word::lit(&terms, 1));
	};
	let b = word::lit(&terms, args[1]);
	if (by == prim::EITHER) b = word::apply(&terms, prim::EQ, b, word::lit(&terms, 1));
	const got = word::apply(&terms, by, a, b, word::lit(&terms, args[2]));
	let goal = 0u64;
	if (word::sort_of(terms.graph[got]) == word::sort::TRUTH) {
		// A truth is compared by picking the word it stands for.
		const picked = word::apply(&terms, prim::PICK, got, word::lit(&terms, 1), word::lit(&terms, 0));
		goal = word::apply(&terms, prim::EQ, picked, word::lit(&terms, expected));
	} else {
		goal = word::apply(&terms, prim::EQ, got, word::lit(&terms, expected));
	};
	return check(p, terms.graph, [], [goal]);
};

@test fn every_primitive_means_the_same_to_z3() void = {
	let p = new(4000);
	defer finish(&p);
	let r = mersenne::seeded(3);
	const prims: [19]prim = [
		prim::ADD, prim::SUB, prim::MUL, prim::AND, prim::OR, prim::XOR,
		prim::NOT, prim::SHL, prim::LSHR, prim::EQ, prim::SLT, prim::ULT,
		prim::INVERT, prim::EITHER, prim::PICK, prim::SEXT8, prim::SEXT32,
		prim::ZEXT32, prim::MULO,
	];
	for (let by .. prims) {
		for (let i = 0; i < 40; i += 1) {
			let args = [any(&r), any(&r), any(&r)];
			if (by == prim::INVERT || by == prim::EITHER) {
				args[0] &= 1;
				args[1] &= 1;
			};
			if (i % 8 == 0 && by != prim::INVERT && by != prim::EITHER) args[1] = args[0];
			assert(states(&p, by, args, 0) == verdict::PROVEN);
			assert(states(&p, by, args, 1) == verdict::REFUTED);
		};
	};
};

@test fn the_edges_of_a_signed_product() void = {
	let p = new(4000);
	defer finish(&p);
	// -1 times a large negative fits, -2^63 fits, 2^63 does not.
	const pairs: [4][2]u64 = [
		[~0u64, 10420361904468226606], [1 << 62, ~1u64], [1 << 63, ~0u64], [1 << 32, 1 << 31],
	];
	const fits: [4]u64 = [0, 0, 1, 1];
	for (let i = 0z; i < len(pairs); i += 1) {
		let d = word::domain { ... };
		assert(word::apply(&d, prim::MULO, pairs[i][0], pairs[i][1]) == fits[i]);
		assert(states(&p, prim::MULO, [pairs[i][0], pairs[i][1], 0], 0) == verdict::PROVEN);
	};
};

// Memory: what the graph stores and reads at aligned addresses is what concrete memory does.
@test fn memory_means_the_same_to_z3() void = {
	let p = new(4000);
	defer finish(&p);
	let r = mersenne::seeded(5);
	for (let i = 0; i < 100; i += 1) {
		let values = word::domain { ... };
		defer word::finish(&values);
		let terms = word::domain { symbolic = true, ... };
		defer word::finish(&terms);
		const at = mersenne::bits(&r, 64) & ~7u64;
		const other = if (i % 2 == 0) at else mersenne::bits(&r, 64) & ~7u64;
		const v = mersenne::bits(&r, 64);
		const stored = word::apply(&values, prim::STORE, 0, at, v);
		const got = word::apply(&values, prim::LOAD, stored, other);

		const s = word::leaf(&terms, unknown::MEMORY);
		const under = word::apply(&terms, prim::LOAD, s, word::lit(&terms, other));
		const assume = word::apply(&terms, prim::EQ, under, word::lit(&terms, word::background(other)));
		const after = word::apply(&terms, prim::STORE, s, word::lit(&terms, at), word::lit(&terms, v));
		const read = word::apply(&terms, prim::LOAD, after, word::lit(&terms, other));
		const goal = word::apply(&terms, prim::EQ, read, word::lit(&terms, got));
		assert(check(&p, terms.graph, [assume], [goal]) == verdict::PROVEN);
	};
};

@test fn what_is_not_known_to_hold_is_not_proven() void = {
	let p = new(4000);
	defer finish(&p);
	let d = word::domain { symbolic = true, ... };
	defer word::finish(&d);
	const a = word::leaf(&d, unknown::A);
	const c = word::leaf(&d, unknown::C);
	const same = word::apply(&d, prim::EQ, a, c);
	assert(check(&p, d.graph, [], [same]) == verdict::REFUTED);
	// Nor a formula that z3 cannot read, and the next question is answered again.
	const broken = word::apply(&d, prim::EQ, a, same);
	assert(check(&p, d.graph, [], [broken]) == verdict::UNKNOWN);
	d.graph = d.graph[..len(d.graph) - 1];
	const itself = word::apply(&d, prim::EQ, a, a);
	assert(check(&p, d.graph, [], [itself]) == verdict::PROVEN);
};
