// Cuts snacc source into tokens, as docs/spec/text.md says.
use reference::tree;

// The symbols and keywords stand for themselves; LINE is a new line that separates.
export type kind = enum {
	SMALL, SELF, BIG, BLANK, NUMBER, CHARACTER, TEXT, END, LINE,

	DECLARE, ARROW, THEN, SAME, DIFFERENT, AT_MOST, AT_LEAST, UPTO, EQUALS, COLON, BAR, DOT, QUESTION,
	LESS, MORE, PLUS, MINUS, STAR, SLASH, PERCENT, AMPERSAND, OPEN_GROUP, CLOSE_GROUP, OPEN_LIST,
	CLOSE_LIST, OPEN_BLOCK, CLOSE_BLOCK, COMMA,

	VAR, IF, ELSE, FOR, WHILE, BREAK, CONTINUE, RETURN, IS, IN, AND, OR, NOT, USE, RULE, INTERFACE, ANY, TEST,
};

export type token = struct {
	at: tree::place,
	kind: kind,
	value: value,
};

// What a token holds besides its kind: a number, a character, a name or the parts of a text.
export type value = (void | u64 | u8 | str | tree::quote);

// How a kind is named in a message.
const names: [_]str = [
	"small", "small", "big", "_", "number", "character", "text", "end", ",",

	":=", "->", "=>", "==", "!=", "<=", ">=", "..", "=", ":", "|", ".", "?",
	"<", ">", "+", "-", "*", "/", "%", "&", "(", ")", "[",
	"]", "{", "}", ",",

	"var", "if", "else", "for", "while", "break", "continue", "return", "is", "in", "and", "or", "not", "use", "rule", "interface", "any", "test",
];

export fn written(k: kind) str = names[k: int];

// Whether a token of kind `have` will do where `want` is asked for: `self` is a small name and a new line a comma.
export fn fits(have: kind, want: kind) bool =
	have == want || want == kind::SMALL && have == kind::SELF || want == kind::COMMA && have == kind::LINE;

// Nothing can begin with one of these, so the line before goes on. A `-`, a `&` and a bracket can.
fn continues(k: kind) bool = {
	switch (k) {
	case kind::ELSE, kind::AND, kind::OR, kind::IS, kind::IN, kind::BAR, kind::DOT, kind::QUESTION, kind::EQUALS,
		kind::COLON, kind::DECLARE, kind::ARROW, kind::THEN, kind::SAME, kind::DIFFERENT, kind::AT_MOST,
		kind::AT_LEAST, kind::UPTO, kind::LESS, kind::MORE, kind::PLUS, kind::STAR, kind::SLASH, kind::PERCENT =>
		return true;
	case =>
		return false;
	};
};

// A line that ends in one of these goes on.

fn goes_on(k: kind) bool = {
	switch (k) {
	case kind::EQUALS, kind::DECLARE, kind::ARROW, kind::THEN, kind::SAME, kind::DIFFERENT, kind::AT_MOST,
		kind::AT_LEAST, kind::LESS, kind::MORE, kind::PLUS, kind::MINUS, kind::STAR, kind::SLASH, kind::PERCENT,
		kind::UPTO, kind::BAR, kind::DOT, kind::COLON, kind::COMMA, kind::LINE, kind::OPEN_GROUP, kind::OPEN_LIST,
		kind::OPEN_BLOCK, kind::AMPERSAND, kind::IS, kind::IN, kind::AND, kind::OR, kind::NOT, kind::VAR, kind::IF,
		kind::ELSE, kind::USE, kind::RULE, kind::INTERFACE, kind::ANY, kind::TEST =>
		return true;
	case =>
		return false;
	};
};
