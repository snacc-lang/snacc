use fmt;
use reference::lex;
use reference::tree;

def DEFINITIONS: str = "only definitions stand here";

fn file(p: *parser) (*tree::node | tree::refused) = {
	const items = many(p, lex::kind::END, &file_item)?;
	return tree::new(tree::place { line = 1, column = 1 }, tree::file { items = items });
};

fn file_item(p: *parser) (*tree::node | tree::refused) = {
	const t = now(p).at;
	if (eat(p, lex::kind::USE)) {
		let path: []str = [];
		append(path, word(p, lex::kind::SMALL)?)!;
		for (eat(p, lex::kind::DOT)) {
			append(path, word(p, lex::kind::SMALL)?)!;
		};
		return tree::new(t, tree::use_ { path = path });
	};
	if (eat(p, lex::kind::TEST)) return test_item(p, t);
	if (now(p).kind == lex::kind::BIG) return kind_line(p);
	if (now(p).kind == lex::kind::SMALL && ahead(p, 1).kind == lex::kind::DOT) return adds(p, t);
	return named(p);
};

// Functions for a type of another file: its path and a block.
fn adds(p: *parser, t: tree::place) (*tree::node | tree::refused) = {
	let path: []str = [];
	append(path, word(p, lex::kind::SMALL)?)!;
	for (eat(p, lex::kind::DOT) && !at(p, lex::kind::BIG)) {
		append(path, word(p, lex::kind::SMALL)?)!;
	};
	append(path, word(p, lex::kind::BIG)?)!;
	const of = params_of(p)?;
	need(p, lex::kind::OPEN_BLOCK)?;
	return tree::new(t, tree::adds { path = path, of = of, members = many(p, lex::kind::CLOSE_BLOCK, &named)? });
};

// A test: its name as a plain text, and a block.
fn test_item(p: *parser, t: tree::place) (*tree::node | tree::refused) = {
	if (!at(p, lex::kind::TEXT)) {
		return refuse(p, tree::code::GRAMMAR_EXPECTED, "test takes the name of the test as a text, so it cannot be a name itself");
	};
	const named_ = next(p);
	const name = named_.value as tree::quote;
	if (len(name.blocks) != 0) {
		return tree::refuse(tree::code::GRAMMAR_EXPECTED, "the name of a test is a plain text, without { } parts", named_.at);
	};
	return tree::new(t, tree::test_ { name = name.runs[0], body = block(p)? });
};

// A capital name: an interface, or a type with its functions.
fn kind_line(p: *parser) (*tree::node | tree::refused) = {
	const t = next(p);
	const name = t.value as str;
	const of = params_of(p)?;
	if (eat(p, lex::kind::OPEN_BLOCK)) {
		let path: []str = [];
		append(path, name)!;
		return tree::new(t.at, tree::adds { path = path, of = of, members = many(p, lex::kind::CLOSE_BLOCK, &named)? });
	};
	need(p, lex::kind::EQUALS)?;
	if (eat(p, lex::kind::INTERFACE)) {
		need(p, lex::kind::OPEN_BLOCK)?;
		const members = many(p, lex::kind::CLOSE_BLOCK, &member)?;
		return tree::new(t.at, tree::interface { name = name, of = of, members = members });
	};
	switch (now(p).kind) {
	case lex::kind::NUMBER, lex::kind::CHARACTER, lex::kind::TEXT, lex::kind::OPEN_LIST =>
		return small(t, "a value");
	case => void;
	};
	const type_ = kind_at(p)?;
	if (type_.kind is tree::arrow) return small(t, "a function");
	let members: []*tree::node = [];
	if (eat(p, lex::kind::OPEN_BLOCK)) {
		members = many(p, lex::kind::CLOSE_BLOCK, &named)?;
	};
	return tree::new(t.at, tree::kind_of { name = name, of = of, type_ = type_, members = members });
};

fn small(t: lex::token, what: str) tree::refused = tree::refuse(tree::code::NAME_CASE,
	fmt::asprintf("{} is {}, so it is written in small letters", t.value as str, what)!, t.at);

fn member(p: *parser) (*tree::node | tree::refused) = {
	const at_ = now(p).at;
	const name = word(p, lex::kind::SMALL)?;
	need(p, lex::kind::COLON)?;
	return tree::new(at_, tree::member { name = name, type_ = kind_own(p, true)? });
};

fn named(p: *parser) (*tree::node | tree::refused) = {
	if (!at(p, lex::kind::SMALL)) {
		return refuse(p, tree::code::GRAMMAR_FILE, DEFINITIONS);
	};
	const t = next(p);
	const of = params_of(p)?;
	let type_: nullable *tree::node = null;
	if (eat(p, lex::kind::COLON)) {
		type_ = kind_at(p)?;
	};
	if (!at(p, lex::kind::EQUALS)) {
		return refuse(p, tree::code::GRAMMAR_FILE, DEFINITIONS);
	};
	next(p);
	return tree::new(t.at, tree::named { name = t.value as str, of = of, type_ = type_, value = expr(p)? });
};

// The type parameters of a definition, each with the interfaces it is bound to.
fn params_of(p: *parser) ([]tree::bound | tree::refused) = {
	let out: []tree::bound = [];
	if (!eat(p, lex::kind::OPEN_GROUP)) return out;
	const head = open_list(p);
	for (more(p, lex::kind::CLOSE_GROUP)?) {
		let one = tree::bound { name = word(p, lex::kind::BIG)?, by = [] };
		if (eat(p, lex::kind::COLON)) {
			for (true) {
				if (!at(p, lex::kind::BIG) && !at(p, lex::kind::SMALL)) return refuse(p, tree::code::GRAMMAR_TYPE, "an interface is needed here");
				append(one.by, single(p, false)?)!;
				if (!eat(p, lex::kind::PLUS)) break;
			};
		};
		append(out, one)!;
		separator(p, lex::kind::CLOSE_GROUP)?;
	};
	close_list(p, head);
	return out;
};
