use fmt;
use reference::tree;
use strings;

fn read(source: str) (*tree::node | tree::refused) = parse(strings::toutf8(source));

fn refused(source: str, expected: str) void = {
	match (read(source)) {
	case *tree::node =>
		fmt::errorfln("accepted: {}", source)!;
		abort();
	case let r: tree::refused =>
		const said = tree::words(r);
		defer free(said);
		if (said != expected) {
			fmt::errorfln("said {}, not {}", said, expected)!;
			abort();
		};
	};
};

fn first(source: str) *tree::node = (read(source)!.kind as tree::file).items[0];

fn value(source: str) *tree::node = (first(source).kind as tree::named).value;

@test fn columns_count_characters_not_bytes() void = {
	refused("x = (\"é€\", $)", "1:12: '$' has no meaning in snacc [text.symbol]");
	refused("// é\nx = \"é{ y z }\"", "2:11: expected ,, found small [grammar.expected]");
	refused("x = 'é'", "1:7: a character is one byte between quotes [text.character]");
};

@test fn a_character_is_quoted_as_the_judge_in_python_does() void = {
	refused("x = é", "1:5: 'é' has no meaning in snacc [text.symbol]");
	refused("x = \u00a0", "1:5: '\\xa0' has no meaning in snacc [text.symbol]");
	refused("x = \u2028", "1:5: '\\u2028' has no meaning in snacc [text.symbol]");
};

@test fn a_file_that_is_not_utf8_is_refused() void = {
	const r = parse([0x78, 0x0a, 0x20, 0xff]) as tree::refused;
	assert(r.code == tree::code::TEXT_SYMBOL && r.at.line == 2 && r.at.column == 2);
};

@test fn the_lowest_number_needs_its_minus() void = {
	const n = value("x = -9223372036854775808").kind as tree::number;
	assert(n.value == -9223372036854775807 - 1);
	refused("x = 9223372036854775808", "1:5: this number does not fit in an Int [text.number_size]");
	refused("x = 9223372036854775809", "1:5: this number does not fit in an Int [text.number_size]");
};

@test fn a_prefix_may_stand_twice_as_in_python() void = {
	assert((value("x = 0x0x1f").kind as tree::number).value == 31);
	refused("x = 0x0x", "1:5: this is not a number [text.number]");
};

@test fn a_line_goes_on_after_an_operator() void = {
	const sum = value("x = 1 +\n2").kind as tree::operator;
	assert(sum.op == tree::sign::ADD);
	const sum = value("x = 1\n+ 2").kind as tree::operator;
	assert(sum.op == tree::sign::ADD);
	refused("+ 2", "1:1: only definitions stand here [grammar.file]");
};

@test fn a_text_holds_runs_and_blocks_in_turn() void = {
	const q = value("x = \"a{ \"b{c}\" }\\{\"").kind as tree::quote;
	assert(len(q.runs) == 2 && len(q.blocks) == 1);
	assert(strings::fromutf8(q.runs[0])! == "a" && strings::fromutf8(q.runs[1])! == "{");
	assert(q.blocks[0].kind is tree::block);
};

@test fn a_brace_after_empty_parentheses_is_a_body_outside_a_condition() void = {
	assert(value("x = () {}").kind is tree::function);
	const body = (value("x = () { if f == () {} }").kind as tree::function).body;
	const line = (body.kind as tree::block).lines[0].kind as tree::if_;
	assert((line.test.kind as tree::operator).b.kind is tree::group);
};

fn nested(open: str, inner: str, close: str, n: size) str = {
	let parts: []str = [];
	defer free(parts);
	append(parts, "x = ")!;
	for (let i = 0z; i < n; i += 1) {
		append(parts, open)!;
	};
	append(parts, inner)!;
	for (let i = 0z; i < n; i += 1) {
		append(parts, close)!;
	};
	return strings::concat(parts...)!;
};

fn too_deep(open: str, inner: str, close: str, n: size) bool = {
	const source = nested(open, inner, close, n);
	defer free(source);
	return match (read(source)) {
	case *tree::node => yield false;
	case let r: tree::refused => yield r.code == tree::code::MEMORY;
	};
};

@test fn deep_nesting_is_refused_before_the_stack_ends() void = {
	assert(!too_deep("[", "", "]", 500));
	assert(too_deep("[", "", "]", DEPTH));
	assert(too_deep("(", "1", ")", 100000));
	assert(too_deep("{", "", "}", 100000));
	assert(too_deep("- ", "a", "", 100000));
	assert(too_deep("\"{", "1", "}\"", DEPTH + 1));
};
