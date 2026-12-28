use reference::lex;
use reference::tree;

fn block(p: *parser) (*tree::node | tree::refused) = {
	enter(p)?;
	const at = need(p, lex::kind::OPEN_BLOCK)?.at;
	const found = many(p, lex::kind::CLOSE_BLOCK, &line)?;
	leave(p);
	return tree::new(at, tree::block { lines = found });
};

fn line(p: *parser) (*tree::node | tree::refused) = {
	const t = now(p).at;
	if (at(p, lex::kind::TEST)) {
		return refuse(p, tree::code::GRAMMAR_FILE, "a test stands in a file, outside every type and block");
	};
	if (eat(p, lex::kind::VAR)) {
		const name = word(p, lex::kind::SMALL)?;
		let type_: nullable *tree::node = null;
		if (eat(p, lex::kind::COLON)) {
			type_ = kind_at(p)?;
		};
		need(p, lex::kind::EQUALS)?;
		return tree::new(t, tree::variable { name = name, type_ = type_, value = expr(p)? });
	};
	if (now(p).kind == lex::kind::IF) return condition_line(p);
	if (eat(p, lex::kind::FOR)) return for_line(p, t);
	if (eat(p, lex::kind::WHILE)) return while_line(p, t);
	let left = expr(p)?;
	if (at(p, lex::kind::BAR)) {
		return refuse(p, tree::code::GRAMMAR_EXPECTED, "| joins patterns inside is, or alternatives of a type");
	};
	if (eat(p, lex::kind::THEN)) return tree::new(t, tree::arm { test = left, value = expr(p)? });
	if (at(p, lex::kind::DECLARE)) return change(p, left);
	let type_: nullable *tree::node = null;
	if (at(p, lex::kind::COLON)) {
		if (!(left.kind is tree::name)) {
			return refuse(p, tree::code::GRAMMAR_PATTERN, "only a name can be given a type");
		};
		next(p);
		type_ = kind_at(p)?;
		if (!at(p, lex::kind::EQUALS)) {
			need(p, lex::kind::EQUALS)?;
		};
	};
	if (!eat(p, lex::kind::EQUALS)) return left;
	left = pattern_of(left)?;
	const value = expr(p)?;
	let otherwise: nullable *tree::node = null;
	if (eat(p, lex::kind::ELSE)) {
		need(p, lex::kind::THEN)?;
		otherwise = expr(p)?;
	};
	return tree::new(t, tree::define { left = left, type_ = type_, value = value, otherwise = otherwise });
};

fn for_line(p: *parser, t: tree::place) (*tree::node | tree::refused) = {
	const named = condition(p)?;
	if (!at(p, lex::kind::IN)) return refuse(p, tree::code::GRAMMAR_EXPECTED, "for goes through something");
	const left = pattern_of(named)?;
	next(p);
	const over = condition(p)?;
	return tree::new(t, tree::each { left = left, over = over, body = block(p)? });
};

// Only a break ends `while True`, so it is a loop without a test.
fn while_line(p: *parser, t: tree::place) (*tree::node | tree::refused) = {
	const test = condition(p)?;
	if (at(p, lex::kind::IN)) return refuse(p, tree::code::GRAMMAR_EXPECTED, "while takes a condition");
	const endless = match (test.kind) {
	case let k: tree::capital => yield k.name == "True";
	case => yield false;
	};
	return tree::new(t, tree::loop { test = if (endless) null else test, body = block(p)? });
};

fn condition(p: *parser) (*tree::node | tree::refused) = {
	if (at(p, lex::kind::OPEN_BLOCK)) {
		return refuse(p, tree::code::GRAMMAR_VALUE, "a condition comes before the block");
	};
	p.head = true;
	const e = expr(p)?;
	p.head = false;
	return e;
};

fn condition_line(p: *parser) (*tree::node | tree::refused) = {
	enter(p)?;
	const at_ = need(p, lex::kind::IF)?.at;
	const test = condition(p)?;
	const body = block(p)?;
	let other: nullable *tree::node = null;
	if (eat(p, lex::kind::ELSE)) {
		other = if (now(p).kind == lex::kind::IF) condition_line(p)? else block(p)?;
	};
	leave(p);
	return tree::new(at_, tree::if_ { test = test, body = body, other = other });
};

fn change(p: *parser, left: *tree::node) (*tree::node | tree::refused) = {
	place(left)?;
	const at_ = need(p, lex::kind::DECLARE)?.at;
	return tree::new(at_, tree::change { place = left, value = expr(p)? });
};

// Only a name, or a part of one, can be changed or lent. A loop, since a chain of parts has no bound.
fn place(e: *tree::node) (void | tree::refused) = {
	let e = e;
	for (true) {
		match (e.kind) {
		case tree::name => return;
		case let x: tree::part => e = x.of;
		case let x: tree::index => e = x.of;
		case =>
			return tree::refuse(tree::code::GRAMMAR_PLACE, "only a name, or a part of one, can be changed or lent", e.at);
		};
	};
};
