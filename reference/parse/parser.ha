// Makes a tree from the tokens of reference::lex. Each concern of the parser is a file beside this one.
use fmt;
use reference::lex;
use reference::tree;

type parser = struct {
	tokens: []lex::token,
	i: size,
	// Inside a condition, where `() {` is not a function.
	head: bool,
	depth: size,
	deepest: size,
};

// The tree of a file, of kind `tree::file`, or why it is not snacc.
export fn parse(source: []u8) (*tree::node | tree::refused) = {
	const limit = deepest();
	let p = parser { tokens = lex::tokens(source, &inner, limit)?, deepest = limit, ... };
	defer free(p.tokens);
	return file(&p);
};

fn inner(tokens: []lex::token, depth: size, deepest: size) (*tree::node | tree::refused) = {
	let p = parser { tokens = tokens, depth = depth, deepest = deepest, ... };
	const n = block(&p)?;
	need(&p, lex::kind::END)?;
	return n;
};

fn now(p: *parser) *lex::token = &p.tokens[p.i];

fn ahead(p: *parser, n: size) *lex::token = {
	const last = len(p.tokens) - 1;
	return &p.tokens[if (p.i + n < last) p.i + n else last];
};

fn at(p: *parser, k: lex::kind) bool = lex::fits(now(p).kind, k);

fn next(p: *parser) lex::token = {
	const t = *now(p);
	if (t.kind != lex::kind::END) {
		p.i += 1;
	};
	return t;
};

fn eat(p: *parser, k: lex::kind) bool = {
	if (!at(p, k)) return false;
	next(p);
	return true;
};

fn need(p: *parser, k: lex::kind) (lex::token | tree::refused) = {
	if (at(p, k)) return next(p);
	return refuse(p, tree::code::GRAMMAR_EXPECTED, fmt::asprintf("expected {}, found {}", lex::written(k), found(p))!);
};

// The next token as a name.
fn word(p: *parser, k: lex::kind) (str | tree::refused) = {
	const t = need(p, k)?;
	return t.value as str;
};

fn found(p: *parser) str = {
	switch (now(p).kind) {
	case lex::kind::LINE =>
		return "the end of the line";
	case lex::kind::END =>
		return "the end of the file";
	case =>
		return lex::written(now(p).kind);
	};
};

fn refuse(p: *parser, code: tree::code, text: str) tree::refused = tree::refuse(code, text, now(p).at);

fn lines(p: *parser) void = {
	for (now(p).kind == lex::kind::LINE) {
		next(p);
	};
};

// What stands between brackets: each call reads one.
type reader = fn(p: *parser) (*tree::node | tree::refused);

// Before each item of a list separated by lines or commas: false once the closing bracket is eaten.
fn more(p: *parser, close: lex::kind) (bool | tree::refused) = {
	if (eat(p, close)) return false;
	if (at(p, lex::kind::COMMA)) {
		return refuse(p, tree::code::GRAMMAR_EXPECTED, "nothing stands before this comma");
	};
	return true;
};

// After each item: the separator, unless the closing bracket follows.
fn separator(p: *parser, close: lex::kind) (void | tree::refused) = {
	if (at(p, close)) return;
	need(p, lex::kind::COMMA)?;
	lines(p);
	if (p.tokens[p.i - 1].kind == lex::kind::LINE && eat(p, lex::kind::COMMA)) {
		lines(p);
	};
};

// Starts a list: a condition around it does not reach inside. Gives what `close_list` puts back.
fn open_list(p: *parser) bool = {
	lines(p);
	const head = p.head;
	p.head = false;
	return head;
};

fn close_list(p: *parser, head: bool) void = p.head = head;

fn many(p: *parser, close: lex::kind, item: *reader) ([]*tree::node | tree::refused) = {
	let out: []*tree::node = [];
	const head = open_list(p);
	for (more(p, close)?) {
		append(out, item(p)?)!;
		separator(p, close)?;
	};
	close_list(p, head);
	return out;
};
