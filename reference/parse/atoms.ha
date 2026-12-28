use fmt;
use reference::lex;
use reference::tree;

// A number one too large for an Int is only right behind a minus.
fn fit(t: lex::token) (void | tree::refused) = {
	match (t.value) {
	case let n: u64 =>
		if (n == 1u64 << 63) {
			return tree::refuse(tree::code::TEXT_NUMBER_SIZE, "this number does not fit in an Int", t.at);
		};
	case => void;
	};
};

// The node of a number, a character or a text.
fn constant(t: lex::token) *tree::node = {
	match (t.value) {
	case let n: u64 =>
		return tree::new(t.at, tree::number { value = n: i64 });
	case let c: u8 =>
		return tree::new(t.at, tree::character { value = c });
	case let q: tree::quote =>
		return tree::new(t.at, q);
	case =>
		abort("not a constant");
	};
};

fn atom(p: *parser) (*tree::node | tree::refused) = {
	const t = *now(p);
	switch (t.kind) {
	case lex::kind::NUMBER, lex::kind::CHARACTER, lex::kind::TEXT =>
		fit(t)?;
		next(p);
		return constant(t);
	case lex::kind::USE =>
		next(p);
		if (!at(p, lex::kind::TEXT)) {
			return refuse(p, tree::code::GRAMMAR_EXPECTED, "the name of a file is needed here, as a text");
		};
		const path = next(p);
		const name = path.value as tree::quote;
		if (len(name.blocks) != 0) {
			return tree::refuse(tree::code::GRAMMAR_EXPECTED, "the name of a file is a plain text, without { } parts", path.at);
		};
		return tree::new(t.at, tree::content { path = name.runs[0] });
	case lex::kind::SMALL, lex::kind::SELF =>
		next(p);
		return tree::new(t.at, tree::name { name = t.value as str });
	case lex::kind::BIG =>
		next(p);
		return tree::new(t.at, tree::capital { name = t.value as str });
	case lex::kind::BLANK =>
		next(p);
		return tree::new(t.at, tree::blank);
	case lex::kind::OPEN_BLOCK =>
		return block(p);
	case lex::kind::OPEN_GROUP =>
		return if (function_ahead(p)) function(p) else grouped(p);
	case lex::kind::OPEN_LIST =>
		next(p);
		return tree::new(t.at, tree::list { items = many(p, lex::kind::CLOSE_LIST, &expr)? });
	case =>
		return refuse(p, tree::code::GRAMMAR_VALUE, fmt::asprintf("a value is needed here, found {}", found(p))!);
	};
};

// A group of one unnamed part is that part.
fn grouped(p: *parser) (*tree::node | tree::refused) = {
	const at_ = now(p).at;
	const found = items(p, &expr)?;
	if (len(found) == 1 && found[0].name == "") {
		const one = found[0].value;
		free(found);
		match (one.kind) {
		case (tree::fits | tree::both) =>
			return tree::new(at_, tree::parens { of = one });
		case =>
			return one;
		};
	};
	let named = 0z;
	for (let i .. found) {
		if (i.name != "") {
			named += 1;
		};
	};
	if (named != 0 && named != len(found)) {
		return tree::refuse(tree::code::GROUP_ORDER, "name all parts of a group or none", at_);
	};
	return tree::new(at_, tree::group { items = found });
};

// Whether the `(` here opens the parameters of a function.
fn function_ahead(p: *parser) bool = {
	const a = ahead(p, 1).kind;
	const b = ahead(p, 2).kind;
	if (a == lex::kind::CLOSE_GROUP) {
		return b == lex::kind::ARROW || b == lex::kind::OPEN_BLOCK && !p.head;
	};
	if ((lex::fits(a, lex::kind::SMALL) || a == lex::kind::BLANK) && (b == lex::kind::COLON
			|| a == lex::kind::SELF && (lex::fits(b, lex::kind::COMMA) || b == lex::kind::CLOSE_GROUP))) {
		return true;
	};
	return a == lex::kind::AMPERSAND && (b == lex::kind::SELF || b == lex::kind::VAR && ahead(p, 3).kind == lex::kind::SELF);
};

fn function(p: *parser) (*tree::node | tree::refused) = {
	const at_ = now(p).at;
	const found = params(p)?;
	let gives: nullable *tree::node = null;
	if (eat(p, lex::kind::ARROW)) {
		gives = kind_at(p)?;
	};
	return tree::new(at_, tree::function { params = found, gives = gives, body = block(p)? });
};

fn params(p: *parser) ([]*tree::node | tree::refused) = {
	need(p, lex::kind::OPEN_GROUP)?;
	return many(p, lex::kind::CLOSE_GROUP, &param);
};

fn param(p: *parser) (*tree::node | tree::refused) = {
	const at_ = now(p).at;
	const lent = eat(p, lex::kind::AMPERSAND);
	const changes = lent && eat(p, lex::kind::VAR);
	const self = now(p).kind == lex::kind::SELF;
	const name = word(p, lex::kind::SMALL)?;
	if (self && !at(p, lex::kind::COLON)) {
		const how = if (changes) tree::how::CHANGES else if (lent) tree::how::READS else tree::how::VALUE;
		return tree::new(at_, tree::param { name = name, type_ = null, how = how });
	};
	if (lent) {
		return tree::refuse(tree::code::GRAMMAR_EXPECTED, "the & belongs to the type: name: &Type", at_);
	};
	need(p, lex::kind::COLON)?;
	return tree::new(at_, tree::param { name = name, type_ = kind_at(p)?, how = tree::how::VALUE });
};
