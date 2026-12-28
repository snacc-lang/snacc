// The one printer of formulas: the graph of a symbolic run as SMT-LIB.
use fmt;
use io;
use search::word;
use search::word::{prim, unknown};

fn name(u: unknown) str = {
	switch (u) {
	case unknown::A => return "a";
	case unknown::C => return "c";
	case unknown::SP => return "sp";
	case unknown::BP => return "bp";
	case unknown::MEMORY => return "S";
	case unknown::F => return "f";
	case unknown::G => return "g";
	case unknown::K => return "k";
	case unknown::V0 => return "v0";
	case unknown::V1 => return "v1";
	case unknown::V2 => return "v2";
	case unknown::V3 => return "v3";
	};
};

fn sorted(s: word::sort) str = {
	switch (s) {
	case word::sort::WORD => return "(_ BitVec 64)";
	case word::sort::TRUTH => return "Bool";
	case word::sort::MEMORY => return "(Array (_ BitVec 64) (_ BitVec 64))";
	};
};

// What stands before and after the first argument, the others following it.
fn operator(by: prim) (str, str) = {
	switch (by) {
	case prim::ADD => return ("bvadd", "");
	case prim::SUB => return ("bvsub", "");
	case prim::MUL => return ("bvmul", "");
	case prim::AND => return ("bvand", "");
	case prim::OR => return ("bvor", "");
	case prim::XOR => return ("bvxor", "");
	case prim::NOT => return ("bvnot", "");
	case prim::SHL => return ("bvshl", "");
	case prim::LSHR => return ("bvlshr", "");
	case prim::EQ => return ("=", "");
	case prim::SLT => return ("bvslt", "");
	case prim::ULT => return ("bvult", "");
	case prim::INVERT => return ("not", "");
	case prim::EITHER => return ("or", "");
	case prim::PICK => return ("ite", "");
	case prim::SEXT8 => return ("(_ sign_extend 56) ((_ extract 7 0)", ")");
	case prim::SEXT32 => return ("(_ sign_extend 32) ((_ extract 31 0)", ")");
	case prim::ZEXT32 => return ("(_ zero_extend 32) ((_ extract 31 0)", ")");
	case prim::QUO => return ("quotient", "");
	case prim::REM => return ("remainder", "");
	case prim::LOAD => return ("select", "");
	case prim::STORE => return ("store", "");
	case prim::MULO => return ("", "");
	};
};

// A node where it is used: a leaf stands for itself, the rest has a name.
fn term(out: io::handle, graph: []word::node, at: u64) (void | io::error) = {
	match (graph[at]) {
	case let l: word::literal => fmt::fprintf(out, "(_ bv{} 64)", l.value)?;
	case let t: word::truth => fmt::fprint(out, if (t.value) "true" else "false")?;
	case let u: unknown => fmt::fprint(out, name(u))?;
	case word::applied => fmt::fprintf(out, "t{}", at)?;
	};
};

fn definition(out: io::handle, graph: []word::node, at: size, n: word::applied) (void | io::error) = {
	fmt::fprintf(out, "(define-fun t{} () {} ", at, sorted(word::sort_of(n)))?;
	const a = n.args[0]: u64, b = n.args[1]: u64;
	switch (n.by) {
	case prim::MULO =>
		// The product does not survive being cut to 64 bits. Not bvsmul_noovfl, which z3 4.8 gets wrong.
		fmt::fprint(out, "(not (= ((_ sign_extend 64) (bvmul ")?;
		term(out, graph, a)?;
		fmt::fprint(out, " ")?;
		term(out, graph, b)?;
		fmt::fprint(out, ")) (bvmul ((_ sign_extend 64) ")?;
		term(out, graph, a)?;
		fmt::fprint(out, ") ((_ sign_extend 64) ")?;
		term(out, graph, b)?;
		fmt::fprint(out, "))))")?;
	case prim::SHL, prim::LSHR =>
		// The processor takes the low six bits of the amount.
		fmt::fprintf(out, "({} ", operator(n.by).0)?;
		term(out, graph, a)?;
		fmt::fprint(out, " (bvand ")?;
		term(out, graph, b)?;
		fmt::fprint(out, " (_ bv63 64)))")?;
	case =>
		const (before, after) = operator(n.by);
		fmt::fprintf(out, "({}", before)?;
		for (let i = 0z; i < word::arity(n.by); i += 1) {
			fmt::fprint(out, " ")?;
			term(out, graph, n.args[i])?;
			if (i == 0) fmt::fprint(out, after)?;
		};
		fmt::fprint(out, ")")?;
	};
	fmt::fprint(out, ")\n")?;
};

// A whole question: can the assumptions hold while a goal does not?
fn question(
	out: io::handle,
	graph: []word::node,
	assume: []u64,
	goals: []u64,
	millis: u32,
) (void | io::error) = {
	// Naming the logic picks the bit-blasting solver, hundreds of times faster here on stores into memory.
	fmt::fprintf(out, "(reset)\n(set-logic QF_AUFBV)\n(set-option :timeout {})\n", millis)?;
	for (let u = unknown::A; u <= unknown::V3; u += 1) {
		const s = word::sort_of(u);
		fmt::fprintf(out, "(declare-const {} {})\n", name(u), sorted(s))?;
	};
	fmt::fprint(out, "(declare-fun quotient ((_ BitVec 64) (_ BitVec 64)) (_ BitVec 64))\n")?;
	fmt::fprint(out, "(declare-fun remainder ((_ BitVec 64) (_ BitVec 64)) (_ BitVec 64))\n")?;
	for (let i = 0z; i < len(graph); i += 1) {
		match (graph[i]) {
		case let n: word::applied => definition(out, graph, i, n)?;
		case => void;
		};
	};
	for (let p .. assume) {
		fmt::fprint(out, "(assert ")?;
		term(out, graph, p)?;
		fmt::fprint(out, ")\n")?;
	};
	fmt::fprint(out, "(assert (not (and true")?;
	for (let g .. goals) {
		fmt::fprint(out, " ")?;
		term(out, graph, g)?;
	};
	fmt::fprint(out, ")))\n(check-sat)\n(echo \"end\")\n")?;
};
