use reference::lex;
use reference::tree;

def TOGETHER: str = "put parentheses around the part that belongs together";

// Expressions, loosest first.
fn expr(p: *parser) (*tree::node | tree::refused) = {
	const t = now(p).at;
	if (eat(p, lex::kind::RETURN)) {
		let value: nullable *tree::node = null;
		switch (now(p).kind) {
		case lex::kind::COMMA, lex::kind::LINE, lex::kind::CLOSE_BLOCK, lex::kind::CLOSE_GROUP,
			lex::kind::CLOSE_LIST, lex::kind::END => void;
		case =>
			value = expr(p)?;
		};
		return tree::new(t, tree::return_ { value = value });
	};
	if (eat(p, lex::kind::BREAK)) return tree::new(t, tree::break_);
	if (eat(p, lex::kind::CONTINUE)) return tree::new(t, tree::continue_);
	return either(p);
};

fn either(p: *parser) (*tree::node | tree::refused) = {
	let left = both(p)?;
	const word = now(p).kind;
	for (at(p, lex::kind::AND) || at(p, lex::kind::OR)) {
		if (now(p).kind != word) {
			return refuse(p, tree::code::OPERATOR_AND_OR, TOGETHER);
		};
		const t = next(p).at;
		const right = both(p)?;
		left = if (word == lex::kind::AND) tree::new(t, tree::both { a = left, b = right })
			else tree::new(t, tree::either { a = left, b = right });
	};
	return left;
};

fn both(p: *parser) (*tree::node | tree::refused) = {
	enter(p)?;
	const t = now(p).at;
	const out = if (eat(p, lex::kind::NOT)) tree::new(t, tree::not { a = both(p)? }) else compare(p)?;
	leave(p);
	return out;
};

fn comparison(k: lex::kind) (tree::sign | void) = {
	switch (k) {
	case lex::kind::SAME => return tree::sign::SAME;
	case lex::kind::DIFFERENT => return tree::sign::DIFFERENT;
	case lex::kind::LESS => return tree::sign::LESS;
	case lex::kind::MORE => return tree::sign::MORE;
	case lex::kind::AT_MOST => return tree::sign::AT_MOST;
	case lex::kind::AT_LEAST => return tree::sign::AT_LEAST;
	case => void;
	};
};

fn compare(p: *parser) (*tree::node | tree::refused) = {
	let left = range(p)?;
	const t = now(p).at;
	match (comparison(now(p).kind)) {
	case let op: tree::sign =>
		next(p);
		left = tree::new(t, tree::operator { op = op, a = left, b = range(p)? });
	case void =>
		if (eat(p, lex::kind::IS)) {
			if (eat(p, lex::kind::OPEN_BLOCK)) {
				const choices = many(p, lex::kind::CLOSE_BLOCK, &choice)?;
				left = tree::new(t, tree::choose { value = left, choices = choices });
			} else {
				left = tree::new(t, tree::fits { value = left, pattern = pattern(p)? });
			};
		};
	};
	if (comparison(now(p).kind) is tree::sign || at(p, lex::kind::IS)) {
		return refuse(p, tree::code::OPERATOR_CHAIN, "compare two things at a time and join them with and");
	};
	return left;
};

fn choice(p: *parser) (*tree::node | tree::refused) = {
	const at_ = now(p).at;
	const found = pattern(p)?;
	let test: nullable *tree::node = null;
	if (eat(p, lex::kind::AND)) {
		test = either(p)?;
	};
	need(p, lex::kind::THEN)?;
	let value = expr(p)?;
	if (at(p, lex::kind::DECLARE)) {
		value = change(p, value)?;
	};
	return tree::new(at_, tree::choice { pattern = found, test = test, value = value });
};

fn range(p: *parser) (*tree::node | tree::refused) = {
	const left = sum(p)?;
	const t = now(p).at;
	if (!eat(p, lex::kind::UPTO)) return left;
	return tree::new(t, tree::range { a = left, b = sum(p)? });
};

fn sum(p: *parser) (*tree::node | tree::refused) = {
	let left = product(p)?;
	for (true) {
		const op = switch (now(p).kind) {
		case lex::kind::PLUS => yield tree::sign::ADD;
		case lex::kind::MINUS => yield tree::sign::SUBTRACT;
		case => break;
		};
		const t = next(p).at;
		left = tree::new(t, tree::operator { op = op, a = left, b = product(p)? });
	};
	return left;
};

fn product(p: *parser) (*tree::node | tree::refused) = {
	let left = prefix(p)?;
	let seen: (tree::sign | void) = void;
	for (true) {
		const op = switch (now(p).kind) {
		case lex::kind::STAR => yield tree::sign::MULTIPLY;
		case lex::kind::SLASH => yield tree::sign::DIVIDE;
		case lex::kind::PERCENT => yield tree::sign::REMAINDER;
		case => break;
		};
		const t = next(p).at;
		match (seen) {
		case let before: tree::sign =>
			if (before == tree::sign::REMAINDER || op == tree::sign::REMAINDER) {
				return tree::refuse(tree::code::OPERATOR_REMAINDER, TOGETHER, t);
			};
		case void => void;
		};
		seen = op;
		left = tree::new(t, tree::operator { op = op, a = left, b = prefix(p)? });
	};
	return left;
};

fn prefix(p: *parser) (*tree::node | tree::refused) = {
	enter(p)?;
	const t = now(p).at;
	let out: nullable *tree::node = null;
	if (eat(p, lex::kind::MINUS)) {
		if (at(p, lex::kind::NUMBER)) {
			// A minus and a number are one number, so the lowest Int can be written.
			const n = next(p);
			const value = (0u64 - n.value as u64): i64;
			out = postfix(p, tree::new(n.at, tree::number { value = value }))?;
		} else {
			out = tree::new(t, tree::negate { a = prefix(p)? });
		};
	} else if (eat(p, lex::kind::AMPERSAND)) {
		const changes = eat(p, lex::kind::VAR);
		const of = prefix(p)?;
		if (changes) {
			place(of)?;
		};
		out = tree::new(t, tree::lend { changes = changes, of = of });
	} else {
		out = postfix(p, atom(p)?)?;
	};
	leave(p);
	return out as *tree::node;
};

fn postfix(p: *parser, of: *tree::node) (*tree::node | tree::refused) = {
	let e = of;
	for (true) {
		const t = now(p).at;
		if (eat(p, lex::kind::DOT)) {
			if (!at(p, lex::kind::SMALL) && !at(p, lex::kind::BIG)) {
				need(p, lex::kind::SMALL)?;
			};
			e = tree::new(t, tree::part { of = e, name = next(p).value as str });
		} else if (eat(p, lex::kind::OPEN_LIST)) {
			const which = expr(p)?;
			lines(p);
			need(p, lex::kind::CLOSE_LIST)?;
			e = tree::new(t, tree::index { of = e, which = which });
		} else if (at(p, lex::kind::OPEN_GROUP)) {
			e = tree::new(t, tree::call { of = e, items = items(p, &expr)? });
		} else if (eat(p, lex::kind::QUESTION)) {
			e = tree::new(t, tree::pass { of = e });
		} else {
			break;
		};
	};
	return e;
};
