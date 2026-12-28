use fmt;
use reference::lex;
use reference::tree;
use strings;

// An expression that turned out to be the left side of a definition.
fn pattern_of(e: *tree::node) (*tree::node | tree::refused) = {
	match (e.kind) {
	case let x: tree::name =>
		return tree::new(e.at, tree::bind { name = x.name });
	case tree::blank =>
		return tree::new(e.at, tree::any_);
	case let x: tree::number =>
		return tree::new(e.at, tree::literal { value = x.value });
	case let x: tree::character =>
		return tree::new(e.at, tree::literal { value = x.value });
	case => void;
	};
	match (path_of(e)) {
	case let path: []str =>
		return tree::new(e.at, tree::shape { path = path, items = null });
	case void => void;
	};
	match (e.kind) {
	case let x: tree::group =>
		return tree::new(e.at, tree::parts { items = pattern_items(x.items)? });
	case let x: tree::call =>
		match (path_of(x.of)) {
		case let path: []str =>
			const items = alloc(pattern_items(x.items)?)!;
			return tree::new(e.at, tree::shape { path = path, items = items });
		case void => void;
		};
	case => void;
	};
	return tree::refuse(tree::code::GRAMMAR_PATTERN, "this cannot stand left of =", e.at);
};

// `Name` or `module.Name` read as an expression.
fn path_of(e: *tree::node) ([]str | void) = {
	match (e.kind) {
	case let x: tree::capital =>
		let path: []str = [];
		append(path, x.name)!;
		return path;
	case let x: tree::part =>
		if (!capitalized(x.name)) return;
		let back: []str = [];
		defer free(back);
		append(back, x.name)!;
		let of = x.of;
		for (true) {
			match (of.kind) {
			case let y: tree::part =>
				append(back, y.name)!;
				of = y.of;
			case let y: tree::name =>
				append(back, y.name)!;
				break;
			case =>
				return;
			};
		};
		let path: []str = [];
		for (let i = len(back); i > 0; i -= 1) {
			append(path, back[i - 1])!;
		};
		return path;
	case => void;
	};
};

// Whether a name is that of a kind: a capital after any leading `_`.
fn capitalized(name: str) bool = {
	const bytes = strings::toutf8(name);
	let i = 0z;
	for (i < len(bytes) && bytes[i] == '_') {
		i += 1;
	};
	return i < len(bytes) && bytes[i] >= 'A' && bytes[i] <= 'Z';
};

fn pattern_items(found: []tree::item) ([]tree::item | tree::refused) = {
	let out: []tree::item = [];
	for (let i .. found) {
		append(out, tree::item { name = i.name, value = pattern_of(i.value)? })!;
	};
	return out;
};

fn pattern(p: *parser) (*tree::node | tree::refused) = {
	const at_ = now(p).at;
	const first = one(p)?;
	if (!at(p, lex::kind::BAR)) return first;
	let ways: []*tree::node = [];
	append(ways, first)!;
	for (eat(p, lex::kind::BAR)) {
		append(ways, one(p)?)!;
	};
	return tree::new(at_, tree::ways { ways = ways });
};

fn one(p: *parser) (*tree::node | tree::refused) = {
	enter(p)?;
	const out = simple(p)?;
	leave(p);
	return out;
};

fn simple(p: *parser) (*tree::node | tree::refused) = {
	const t = *now(p);
	switch (t.kind) {
	case lex::kind::BLANK =>
		next(p);
		return tree::new(t.at, tree::any_);
	case lex::kind::NUMBER, lex::kind::CHARACTER, lex::kind::TEXT, lex::kind::MINUS =>
		return literal(p);
	case lex::kind::SMALL, lex::kind::SELF, lex::kind::BIG =>
		if (t.kind != lex::kind::BIG && ahead(p, 1).kind != lex::kind::DOT) {
			next(p);
			return tree::new(t.at, tree::bind { name = t.value as str });
		};
		const found = path(p)?;
		let held: nullable *[]tree::item = null;
		if (at(p, lex::kind::OPEN_GROUP)) {
			held = alloc(items(p, &pattern)?)!;
		};
		return tree::new(t.at, tree::shape { path = found, items = held });
	case lex::kind::OPEN_GROUP =>
		const found = items(p, &pattern)?;
		if (len(found) == 1 && found[0].name == "") return found[0].value;
		return tree::new(t.at, tree::parts { items = found });
	case =>
		return refuse(p, tree::code::GRAMMAR_PATTERN, fmt::asprintf("a pattern is needed here, found {}", found(p))!);
	};
};

fn literal(p: *parser) (*tree::node | tree::refused) = {
	const at_ = now(p).at;
	const minus = eat(p, lex::kind::MINUS);
	const v = *now(p);
	if (minus) {
		if (v.kind != lex::kind::NUMBER) {
			need(p, lex::kind::NUMBER)?;
		};
	} else {
		fit(v)?;
	};
	next(p);
	match (v.value) {
	case let n: u64 =>
		return tree::new(at_, tree::literal { value = (if (minus) 0u64 - n else n): i64 });
	case let c: u8 =>
		return tree::new(at_, tree::literal { value = c });
	case let q: tree::quote =>
		if (len(q.blocks) != 0) {
			return tree::refuse(tree::code::GRAMMAR_PATTERN, "a text in a pattern has no { } part", at_);
		};
		return tree::new(at_, tree::literal { value = q.runs[0] });
	case =>
		abort("not a literal");
	};
};

// `module.Name`: small names and then a capital one.
fn path(p: *parser) ([]str | tree::refused) = {
	let out: []str = [];
	for (at(p, lex::kind::SMALL)) {
		append(out, next(p).value as str)!;
		need(p, lex::kind::DOT)?;
	};
	append(out, word(p, lex::kind::BIG)?)!;
	return out;
};
