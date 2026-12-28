use ascii;
use reference::tree;
use strings;

// Reads the block in braces inside a text, from its tokens. It stands `depth` texts deep, of at most `deepest`.
export type reader = fn(tokens: []token, depth: size, deepest: size) (*tree::node | tree::refused);

// Where reading stands. Columns count characters, so it walks decoded text.
type cursor = struct {
	src: []rune,
	i: size,
	line: size,
	// The index that column 1 of this line has; before the start in a block inside a text.
	start: int,
	depth: size,
	deepest: size,
	inner: *reader,
	out: []token,
};

// The tokens of a whole file, closed by END. `inner` is asked for the blocks inside texts, which may stand
// `deepest` deep in each other.
export fn tokens(source: []u8, inner: *reader, deepest: size) ([]token | tree::refused) = {
	const runes = decode(source)?;
	defer free(runes);
	let c = cursor { src = runes, line = 1, start = 0, deepest = deepest, inner = inner, ... };
	scan(&c)?;
	return c.out;
};

fn scan(c: *cursor) (void | tree::refused) = {
	for (c.i < len(c.src)) {
		const r = c.src[c.i];
		if (r == '\n') {
			if (len(c.out) > 0 && !goes_on(c.out[len(c.out) - 1].kind)) {
				add(c, kind::LINE, here(c), void);
			};
			c.i += 1;
			c.line += 1;
			c.start = c.i: int;
		} else if (r == ' ' || r == '\t' || r == '\r') {
			c.i += 1;
		} else if (r == '/' && peek(c, 1) == '/') {
			for (c.i < len(c.src) && c.src[c.i] != '\n') {
				c.i += 1;
			};
		} else if (digit(r)) {
			number(c)?;
		} else if (letter(r) || r == '_') {
			word(c)?;
		} else if (r == '\'') {
			character(c)?;
		} else if (r == '"') {
			text(c)?;
		} else {
			symbol(c)?;
		};
	};
	add(c, kind::END, here(c), void);
};

fn add(c: *cursor, k: kind, at: tree::place, v: value) void = {
	if (continues(k) && len(c.out) > 0 && c.out[len(c.out) - 1].kind == kind::LINE) {
		delete(c.out[len(c.out) - 1]);
	};
	append(c.out, token { at = at, kind = k, value = v })!;
};

fn here(c: *cursor) tree::place = tree::place { line = c.line, column = (c.i: int - c.start + 1): size };

fn refuse(c: *cursor, code: tree::code, text: str) tree::refused = tree::refuse(code, text, here(c));

// The character `n` ahead, or a value past Unicode at the end, so no comparison with a character holds there.
fn peek(c: *cursor, n: size) rune = if (c.i + n < len(c.src)) c.src[c.i + n] else NONE;

def NONE: rune = 0x110000u32: rune;

fn digit(r: rune) bool = ascii::isdigit(r);
fn upper(r: rune) bool = ascii::isupper(r);
fn letter(r: rune) bool = ascii::isalpha(r);
fn inword(r: rune) bool = ascii::isalnum(r) || r == '_';

type mark = (str, kind);

// Longest first where one begins another.
const symbols: [_]mark = [
	(":=", kind::DECLARE), ("->", kind::ARROW), ("=>", kind::THEN), ("==", kind::SAME), ("!=", kind::DIFFERENT),
	("<=", kind::AT_MOST), (">=", kind::AT_LEAST), ("..", kind::UPTO), ("=", kind::EQUALS), (":", kind::COLON),
	("|", kind::BAR), (".", kind::DOT), ("?", kind::QUESTION), ("<", kind::LESS), (">", kind::MORE),
	("+", kind::PLUS), ("-", kind::MINUS), ("*", kind::STAR), ("/", kind::SLASH), ("%", kind::PERCENT),
	("&", kind::AMPERSAND), ("(", kind::OPEN_GROUP), (")", kind::CLOSE_GROUP), ("[", kind::OPEN_LIST),
	("]", kind::CLOSE_LIST), ("{", kind::OPEN_BLOCK), ("}", kind::CLOSE_BLOCK), (",", kind::COMMA),
];

fn symbol(c: *cursor) (void | tree::refused) = {
	const at = here(c);
	for (let s .. symbols) {
		const bytes = strings::toutf8(s.0);
		let i = 0z;
		for (i < len(bytes) && peek(c, i) == bytes[i]: u32: rune) {
			i += 1;
		};
		if (i == len(bytes)) {
			add(c, s.1, at, void);
			c.i += i;
			return;
		};
	};
	return refuse(c, tree::code::TEXT_SYMBOL, meaningless(c.src[c.i]));
};
