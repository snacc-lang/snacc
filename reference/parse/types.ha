use fmt;
use reference::lex;
use reference::tree;

// A type as it is written.
fn kind_at(p: *parser) (*tree::node | tree::refused) = kind_own(p, false);

// `own` allows the self of an interface.
fn kind_own(p: *parser, own: bool) (*tree::node | tree::refused) = {
	enter(p)?;
	const out = whole(p, own)?;
	leave(p);
	return out;
};

fn whole(p: *parser, own: bool) (*tree::node | tree::refused) = {
	const t = now(p).at;
	const first = single(p, own)?;
	if (eat(p, lex::kind::ARROW)) {
		match (first.kind) {
		case let g: tree::group_type =>
			let found: []*tree::node = [];
			for (let i .. g.items) {
				append(found, i.value)!;
			};
			return tree::new(t, tree::arrow { params = found, gives = kind_at(p)? });
		case =>
			return tree::refuse(tree::code::GRAMMAR_TYPE, "parameters stand in parentheses: (Int) -> Int", t);
		};
	};
	if (!at(p, lex::kind::BAR)) {
		match (first.kind) {
		case let g: tree::group_type =>
			if (len(g.items) == 1 && g.items[0].name == "") return g.items[0].value;
		case => void;
		};
		return first;
	};
	let kinds: []*tree::node = [];
	append(kinds, first)!;
	for (eat(p, lex::kind::BAR)) {
		append(kinds, single(p, false)?)!;
	};
	for (let k .. kinds) {
		match (k.kind) {
		case let n: tree::named_type =>
			if (len(n.path) == 1) continue;
		case => void;
		};
		return tree::refuse(tree::code::GRAMMAR_TYPE, "an alternative is a capital name, with or without a group", k.at);
	};
	return tree::new(t, tree::either_type { kinds = kinds });
};

fn single(p: *parser, own: bool) (*tree::node | tree::refused) = {
	enter(p)?;
	const out = alone(p, own)?;
	leave(p);
	return out;
};

fn alone(p: *parser, own: bool) (*tree::node | tree::refused) = {
	const t = now(p).at;
	if (own && now(p).kind == lex::kind::SELF) {
		next(p);
		return tree::new(t, tree::self_type { how = tree::how::VALUE });
	};
	if (eat(p, lex::kind::AMPERSAND)) {
		const changes = eat(p, lex::kind::VAR);
		if (own && now(p).kind == lex::kind::SELF) {
			next(p);
			const how = if (changes) tree::how::CHANGES else tree::how::READS;
			return tree::new(t, tree::self_type { how = how });
		};
		return tree::new(t, tree::ref_type { changes = changes, of = single(p, false)? });
	};
	if (eat(p, lex::kind::ANY)) return tree::new(t, tree::any_type { of = single(p, false)? });
	switch (now(p).kind) {
	case lex::kind::BIG, lex::kind::SMALL, lex::kind::SELF =>
		const found = path(p)?;
		let held: nullable *[]tree::item = null;
		if (at(p, lex::kind::OPEN_GROUP)) {
			held = alloc(type_items(p, false)?)!;
		};
		return tree::new(t, tree::named_type { path = found, items = held });
	case lex::kind::OPEN_GROUP =>
		return tree::new(t, tree::group_type { items = type_items(p, own)? });
	case =>
		return refuse(p, tree::code::GRAMMAR_TYPE, fmt::asprintf("a type is needed here, found {}", found(p))!);
	};
};

// The parts of a group of types: `name: Type` or `Type`.
fn type_items(p: *parser, own: bool) ([]tree::item | tree::refused) = {
	need(p, lex::kind::OPEN_GROUP)?;
	let out: []tree::item = [];
	const head = open_list(p);
	for (more(p, lex::kind::CLOSE_GROUP)?) {
		let name = "";
		if (at(p, lex::kind::SMALL) && ahead(p, 1).kind == lex::kind::COLON) {
			name = next(p).value as str;
			next(p);
		};
		append(out, tree::item { name = name, value = kind_own(p, own)? })!;
		separator(p, lex::kind::CLOSE_GROUP)?;
	};
	close_list(p, head);
	return out;
};
