// The words the model of the machine is written in. Each primitive means two things, the same one:
// a computation on values (eval.ha) and a node of a graph that the prover prints.

export type prim = enum u8 {
	ADD,
	SUB,
	MUL,
	AND,
	OR,
	XOR,
	NOT,
	SHL,
	LSHR,
	EQ,
	SLT,
	ULT,
	INVERT, // of a truth
	EITHER, // of two truths
	PICK,
	SEXT8,
	SEXT32,
	ZEXT32,
	MULO, // a signed product does not fit
	QUO, // division is only known to be a function
	REM,
	LOAD,
	STORE,
};

export type unknown = enum u8 { A, C, SP, BP, MEMORY, F, G, K, V0, V1, V2, V3 };
export type sort = enum u8 { WORD, TRUTH, MEMORY };
export type literal = struct { value: u64 };
export type truth = struct { value: bool };
export type applied = struct { by: prim, args: [3]u32 };
export type node = (literal | truth | unknown | applied);

// A store into concrete memory, on top of the older ones. Memory 0 is untouched.
export type write = struct { older: u64, at: u64, value: u64 };

// Values are words when concrete, else places in the graph.
export type domain = struct {
	symbolic: bool,
	graph: []node,
	writes: []write,
};

export fn finish(d: *domain) void = {
	free(d.graph);
	free(d.writes);
};

export fn reset(d: *domain) void = {
	d.graph = d.graph[..0];
	d.writes = d.writes[..0];
};

fn add(d: *domain, n: node) u64 = {
	append(d.graph, n)!;
	return len(d.graph) - 1;
};

export fn lit(d: *domain, value: u64) u64 =
	if (d.symbolic) add(d, literal { value = value }) else value;

export fn always(d: *domain) u64 =
	if (d.symbolic) add(d, truth { value = true }) else 1;

export fn leaf(d: *domain, which: unknown) u64 = {
	assert(d.symbolic);
	return add(d, which);
};

export fn apply(d: *domain, by: prim, a: u64, b: u64 = 0, c: u64 = 0) u64 =
	if (d.symbolic) add(d, applied { by = by, args = [a: u32, b: u32, c: u32] })
	else eval(d, by, a, b, c);

export fn arity(by: prim) size = {
	switch (by) {
	case prim::NOT, prim::INVERT, prim::SEXT8, prim::SEXT32, prim::ZEXT32 =>
		return 1;
	case prim::PICK, prim::STORE =>
		return 3;
	case prim::ADD, prim::SUB, prim::MUL, prim::AND, prim::OR, prim::XOR,
		prim::SHL, prim::LSHR, prim::EQ, prim::SLT, prim::ULT,
		prim::EITHER, prim::MULO, prim::QUO, prim::REM, prim::LOAD =>
		return 2;
	};
};

export fn sort_of(n: node) sort = {
	match (n) {
	case literal => return sort::WORD;
	case truth => return sort::TRUTH;
	case let u: unknown =>
		return if (u == unknown::MEMORY) sort::MEMORY else sort::WORD;
	case let a: applied =>
		switch (a.by) {
		case prim::EQ, prim::SLT, prim::ULT, prim::INVERT, prim::EITHER, prim::MULO =>
			return sort::TRUTH;
		case prim::STORE =>
			return sort::MEMORY;
		case prim::ADD, prim::SUB, prim::MUL, prim::AND, prim::OR, prim::XOR,
			prim::NOT, prim::SHL, prim::LSHR, prim::PICK, prim::SEXT8,
			prim::SEXT32, prim::ZEXT32, prim::QUO, prim::REM, prim::LOAD =>
			return sort::WORD;
		};
	};
};
