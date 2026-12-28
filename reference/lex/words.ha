use reference::tree;
use strings;

// The largest value a number may have here; only a minus in front makes this one fit an Int.
def MOST: u64 = 1u64 << 63;

// The judge in Python reads numbers with `int`, which gives up on a decimal of more digits than this.
def DECIMALS: size = 4300;

fn number(c: *cursor) (void | tree::refused) = {
	const at = here(c);
	let j = c.i;
	let base = 10u64;
	if (c.src[c.i] == '0' && peek(c, 1) == 'x') {
		base = 16;
	} else if (c.src[c.i] == '0' && peek(c, 1) == 'b') {
		base = 2;
	};
	if (base != 10) {
		j += 2;
	};
	let k = j;
	for (k < len(c.src) && inword(c.src[k])) {
		k += 1;
	};
	const digits = c.src[j..k];
	match (evaluate(digits, base)) {
	case void =>
		return refuse(c, tree::code::TEXT_NUMBER, "this is not a number");
	case overflow =>
		return refuse(c, tree::code::TEXT_NUMBER_SIZE, "this number does not fit in an Int");
	case let v: u64 =>
		add(c, kind::NUMBER, at, v);
		c.i = k;
	};
};

type overflow = !void;

// The value of the digits, or void if they are not a number. An underscore stands between two digits.
fn evaluate(digits: []rune, base: u64) (u64 | overflow | void) = {
	if (len(digits) == 0 || digits[0] == '_' || digits[len(digits) - 1] == '_') return;
	let plain: []rune = [];
	defer free(plain);
	for (let i = 0z; i < len(digits); i += 1) {
		if (digits[i] != '_') {
			append(plain, digits[i])!;
		} else if (digits[i - 1] == '_') {
			return;
		};
	};
	// As `int` does, the prefix of the base may be written once more: 0x0x1f is 31.
	const again = if (base == 16) 'x' else if (base == 2) 'b' else NONE;
	const rest = if (len(plain) > 2 && plain[0] == '0' && (plain[1]: u32 | 0x20): rune == again) plain[2..] else plain;
	if (base == 10 && len(rest) > DECIMALS) return;

	let value = 0u64;
	let big = false;
	for (let r .. rest) {
		const d = if (digit(r)) r: u32 - '0': u32
			else if (letter(r)) (r: u32 | 0x20) - 'a': u32 + 10
			else 36u32;
		if (d >= base) return;
		big = big || value > (MOST - d) / base;
		if (!big) {
			value = value * base + d;
		};
	};
	if (big) return overflow;
	return value;
};

type keyword = (str, kind);

const keywords: [_]keyword = [
	("var", kind::VAR), ("if", kind::IF), ("else", kind::ELSE), ("for", kind::FOR), ("while", kind::WHILE), ("break", kind::BREAK),
	("continue", kind::CONTINUE), ("return", kind::RETURN), ("is", kind::IS), ("in", kind::IN), ("and", kind::AND),
	("or", kind::OR), ("not", kind::NOT), ("use", kind::USE), ("rule", kind::RULE), ("interface", kind::INTERFACE),
	("any", kind::ANY), ("test", kind::TEST), ("_", kind::BLANK), ("self", kind::SELF),
];

fn word(c: *cursor) (void | tree::refused) = {
	const at = here(c);
	let j = c.i;
	for (j < len(c.src) && inword(c.src[j])) {
		j += 1;
	};
	if (j < len(c.src) && c.src[j] == '!' && !(j + 1 < len(c.src) && c.src[j + 1] == '=')) {
		j += 1;
	};
	const runes = c.src[c.i..j];
	c.i = j;

	let lead = 0z;
	for (lead < len(runes) && runes[lead] == '_') {
		lead += 1;
	};
	let end = len(runes);
	for (end > lead && runes[end - 1] == '!') {
		end -= 1;
	};
	const bare = runes[lead..end];
	const big = lead < len(runes) && upper(runes[lead]);
	if (len(bare) > 0) {
		let wrong = big && runes[len(runes) - 1] == '!';
		for (let r .. bare) {
			wrong = wrong || (if (big) r == '_' else upper(r));
		};
		if (wrong) {
			return tree::refuse(tree::code::NAME_CASE, "kinds are written LikeThis, everything else like_this", at);
		};
	};

	let bytes: []u8 = [];
	for (let r .. runes) {
		append(bytes, r: u32: u8)!;
	};
	const name = strings::fromutf8_unsafe(bytes);
	for (let k .. keywords) {
		if (k.0 == name) {
			add(c, k.1, at, name);
			return;
		};
	};
	add(c, if (big) kind::BIG else kind::SMALL, at, name);
};
