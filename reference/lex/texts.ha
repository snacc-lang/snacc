use ascii;
use encoding::utf8;
use reference::tree;

fn hex(r: rune) (u8 | void) = {
	if (digit(r)) return (r: u32 - '0': u32): u8;
	if (ascii::isxdigit(r)) return ((r: u32 | 0x20) - 'a': u32 + 10): u8;
};

// One escape, from its backslash on.
fn escape(c: *cursor) (u8 | tree::refused) = {
	let value: u8 = switch (peek(c, 1)) {
	case 'n' => yield 10;
	case 't' => yield 9;
	case '"' => yield '"';
	case '\'' => yield '\'';
	case '\\' => yield '\\';
	case '{' => yield '{';
	case '}' => yield '}';
	case 'x' =>
		match (hex(peek(c, 2))) {
		case let high: u8 =>
			match (hex(peek(c, 3))) {
			case let low: u8 =>
				c.i += 4;
				return high * 16 + low;
			case void => void;
			};
		case void => void;
		};
		return refuse(c, tree::code::TEXT_ESCAPE, "\\x needs two hex digits");
	case =>
		return refuse(c, tree::code::TEXT_ESCAPE, "this escape does not exist");
	};
	c.i += 2;
	return value;
};

def ONE: str = "a character is one byte between quotes";

fn character(c: *cursor) (void | tree::refused) = {
	const at = here(c);
	c.i += 1;
	const first = peek(c, 0);
	if (first == NONE || first == '\n' || first == '\'') {
		return refuse(c, tree::code::TEXT_CHARACTER, ONE);
	};
	let value = 0u8;
	let single = true;
	if (first == '\\') {
		value = escape(c)?;
	} else {
		single = first: u32 < 0x80;
		value = first: u32: u8;
		c.i += 1;
	};
	if (!single || peek(c, 0) != '\'') {
		return refuse(c, tree::code::TEXT_CHARACTER, ONE);
	};
	c.i += 1;
	add(c, kind::CHARACTER, at, value);
};

def UNCLOSED: str = "this text does not end on its line";

fn text(c: *cursor) (void | tree::refused) = {
	const at = here(c);
	c.i += 1;
	let parts = tree::quote { runs = [], blocks = [] };
	let run: []u8 = [];
	for (true) {
		switch (peek(c, 0)) {
		case NONE, '\n' =>
			return tree::refuse(tree::code::TEXT_UNCLOSED, UNCLOSED, at);
		case '"' =>
			c.i += 1;
			break;
		case '\\' =>
			append(run, escape(c)?)!;
		case '}' =>
			return refuse(c, tree::code::TEXT_BRACE, "a } in a text is written \\}");
		case '{' =>
			append(parts.runs, run)!;
			run = [];
			append(parts.blocks, braced(c, at)?)!;
		case =>
			append(run, utf8::encoderune(c.src[c.i])...)!;
			c.i += 1;
		};
	};
	append(parts.runs, run)!;
	add(c, kind::TEXT, at, parts);
};

// The part of a text in braces is a block: find its end by braces and quotes, then read it on its own.
fn braced(c: *cursor, at: tree::place) (*tree::node | tree::refused) = {
	let depth = 0z;
	let j = c.i;
	let quoted = false;
	for (true) {
		if (j >= len(c.src) || c.src[j] == '\n') {
			return tree::refuse(tree::code::TEXT_UNCLOSED, UNCLOSED, at);
		};
		const e = c.src[j];
		if (e == '\\' && quoted) {
			j += 2;
			continue;
		};
		if (e == '"') {
			quoted = !quoted;
		};
		if (!quoted && e == '{') {
			depth += 1;
		} else if (!quoted && e == '}') {
			depth -= 1;
		};
		j += 1;
		if (depth == 0) break;
	};
	let within = cursor {
		src = c.src[c.i..j],
		line = c.line,
		start = 1 - here(c).column: int,
		depth = c.depth + 1,
		deepest = c.deepest,
		inner = c.inner,
		...
	};
	if (within.depth > within.deepest) {
		return refuse(c, tree::code::MEMORY, "this is nested too deeply to read");
	};
	scan(&within)?;
	defer free(within.out);
	const block = c.inner(within.out, within.depth, within.deepest)?;
	c.i = j;
	return block;
};
