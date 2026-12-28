use bufio;
use io;
use os;
use strings;

@test fn a_refusal_says_where_and_why() void = {
	const r = refuse(code::TEXT_NUMBER, "this is not a number", place { line = 2, column = 5 });
	const said = words(r);
	defer free(said);
	assert(said == "2:5: this is not a number [text.number]");
};

@test fn a_node_keeps_its_kind() void = {
	const at = place { line = 1, column = 1 };
	const n = new(at, negate { a = new(at, number { value = 3 }) });
	match (n.kind) {
	case let x: negate => assert((x.a.kind as number).value == 3);
	case => abort("not a negate");
	};
};

@test fn the_codes_are_those_of_the_spec() void = {
	const file = os::open("docs/spec/refusals.md")!;
	defer io::close(file)!;
	const lines = bufio::newscanner(file);
	defer bufio::finish(&lines);
	let next = 0z;
	for (const line => bufio::scan_line(&lines)!) {
		if (!strings::hasprefix(line, "| `")) continue;
		const (listed, _) = strings::cut(strings::sub(line, 3, strings::end), "`");
		assert(next < len(written) && written[next] == listed, listed);
		next += 1;
	};
	assert(next == len(written));
};
