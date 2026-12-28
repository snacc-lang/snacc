// compiler/learned.sn: instructions and rules as texts, a byte for each number.
use fmt;
use io;
use memio;
use search::machine;
use search::rule;
use strings;

fn quoted(out: io::handle, raw: []u8) void = {
	fmt::fprint(out, "\"")!;
	for (let c .. raw) {
		if (c >= 32 && c < 127 && c != '"' && c != '\\' && c != '{' && c != '}') {
			io::writeall(out, [c])!;
		} else {
			fmt::fprintf(out, "\\x{:.2X}", c)!;
		};
	};
	fmt::fprint(out, "\"")!;
};

fn byte(n: u64) u8 = {
	assert(n < 256, "a number that does not fit into learned.sn");
	return n: u8;
};

// How x86.sn calls what follows the bytes.
fn letter(t: machine::tail) u8 = {
	switch (t) {
	case machine::tail::NOTHING => return 'n';
	case machine::tail::FOUR => return 'f';
	case machine::tail::EIGHT => return 'e';
	case machine::tail::JUMP => return 'j';
	case machine::tail::ONE => return 'o';
	case machine::tail::SECOND => return 's';
	case machine::tail::THIRD => return 't';
	case machine::tail::FOURTH => return 'u';
	case machine::tail::OFFSET => return 'd';
	case machine::tail::AMOUNT => return 'a';
	case machine::tail::PUSHED => return 'p';
	case machine::tail::MARK => abort("a label is nothing that can be learned");
	};
};

export fn text(t: *table) str = {
	let forms: []u8 = [], rules: []u8 = [], code: []u8 = [];
	defer free(forms);
	defer free(rules);
	defer free(code);
	for (let e &.. t.kinds) {
		if (e.number < t.first) continue;
		append(forms, [byte(e.number), letter(rule::tail(&e.kind))]...)!;
		code = code[..0];
		rule::bytes(&e.kind, &code);
		for (let c .. code) {
			const hex = "0123456789ABCDEF";
			const digits = strings::toutf8(hex);
			append(forms, [digits[c >> 4], digits[c & 15]]...)!;
		};
		append(forms, ' ')!;
	};
	for (let r .. t.rules) {
		append(rules, byte(len(r.window)))!;
		for (let w .. r.window) append(rules, byte(w))!;
		for (let g .. r.guards) append(rules, byte(g: u64))!;
		append(rules, byte(len(r.out)))!;
		for (let o .. r.out) append(rules, byte(o))!;
		for (let p .. r.picks) append(rules, byte(p))!;
	};
	const out = memio::dynamic();
	fmt::fprint(&out, "// Written by `search evolve`. Never edit by hand.\nforms = ")!;
	quoted(&out, forms);
	fmt::fprint(&out, "\nrules = ")!;
	quoted(&out, rules);
	fmt::fprint(&out, "\n")!;
	return strings::fromutf8_unsafe(memio::buffer(&out));
};
