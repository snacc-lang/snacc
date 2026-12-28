use bufio;
use fmt;
use io;
use os;
use reference::tree;

// Standard out behind one buffer, which `flush` empties.
let buffer: [65536]u8 = [0...];
let out: nullable *bufio::stream = null;

fn output() io::handle = {
	match (out) {
	case let s: *bufio::stream =>
		return s;
	case null =>
		const s = alloc(bufio::init(os::stdout_file, [], buffer))!;
		out = s;
		return s;
	};
};

fn flush() void = bufio::flush(output())!;

fn put(args: fmt::formattable...) void = {
	for (let a .. args) {
		fmt::fprint(output(), a)!;
	};
};

// Starts the line of one node; its fields follow and `end` closes it.
fn begin(depth: size, what: str) void = put(depth, " ", what);
fn end() void = put("\n");

fn hex(bytes: []u8) void = {
	put(" x");
	for (let b .. bytes) {
		fmt::fprintf(output(), "{:.2x}", b)!;
	};
};

fn write(n: *tree::node) void = node(n, 0);

fn maybe(n: nullable *tree::node, depth: size) void = {
	match (n) {
	case let n: *tree::node =>
		node(n, depth);
	case null =>
		begin(depth, "-");
		end();
	};
};

fn all(found: []*tree::node, depth: size) void = {
	for (let n .. found) {
		node(n, depth);
	};
};

fn items(found: []tree::item, depth: size) void = {
	for (let i .. found) {
		begin(depth, "item");
		put(" =", i.name);
		end();
		node(i.value, depth + 1);
	};
};

fn head(n: *tree::node, depth: size, what: str) void = {
	begin(depth, what);
	put(" ", n.at.line, ":", n.at.column);
};

fn bounds(of: []tree::bound) void = {
	for (let b .. of) {
		put(" ", b.name);
	};
};

// The interfaces that type parameters are bound to.
fn faces(of: []tree::bound, depth: size) void = {
	for (let b .. of) all(b.by, depth);
};

fn path(found: []str) void = {
	for (let step .. found) {
		put(" ", step);
	};
};

fn how(h: tree::how) str = {
	switch (h) {
	case tree::how::VALUE => return "value";
	case tree::how::READS => return "reads";
	case tree::how::CHANGES => return "changes";
	};
};

fn sign(s: tree::sign) str = {
	switch (s) {
	case tree::sign::ADD => return "+";
	case tree::sign::SUBTRACT => return "-";
	case tree::sign::MULTIPLY => return "*";
	case tree::sign::DIVIDE => return "/";
	case tree::sign::REMAINDER => return "%";
	case tree::sign::SAME => return "==";
	case tree::sign::DIFFERENT => return "!=";
	case tree::sign::LESS => return "<";
	case tree::sign::MORE => return ">";
	case tree::sign::AT_MOST => return "<=";
	case tree::sign::AT_LEAST => return ">=";
	};
};
