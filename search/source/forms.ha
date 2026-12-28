// The number and the bytes of every instruction, read from the compiler's own source.
use strconv;
use strings;

export type form = struct { name: str, number: u32, digits: str };

// The source does not say what was looked for.
export type unclear = !str;

fn word_byte(c: u8) bool =
	c >= 'a' && c <= 'z' || c >= 'A' && c <= 'Z' || c >= '0' && c <= '9' || c == '_';

fn is_name(s: str) bool = {
	const b = strings::toutf8(s);
	for (let c .. b) {
		if (!word_byte(c)) return false;
	};
	return len(b) > 0;
};

// Lines of step.sn and x86.sn that say `name = number`.
fn constants(x86: str) []form = {
	let out: []form = [];
	const lines = strings::tokenize(x86, "\n");
	for (let line => strings::next_token(&lines)) {
		const (name, value) = strings::cut(line, " = ");
		if (!is_name(name)) continue;
		match (strconv::stou32(value)) {
		case let n: u32 => append(out, form { name = name, number = n, digits = "" })!;
		case => void;
		};
	};
	return out;
};

// What says the numbers: the steps, and what the machine has beside them. The caller frees it.
export fn names(all: files) str = strings::concat(get(all, "step") as str, "\n", get(all, "x86") as str)!;

fn constant(all: []form, name: str) (u32 | unclear) = {
	for (let f .. all) {
		if (f.name == name) return f.number;
	};
	return name: unclear;
};

// Every `code.form!(step.name, "digits", x86.tail)`.
export fn forms(x86: str, table: str) ([]form | unclear) = {
	const numbers = constants(x86);
	defer free(numbers);
	let out: []form = [];
	let rest = table;
	for (true) {
		const (_, after) = strings::cut(rest, "code.form!(");
		if (after == "") break;
		const (_, after) = strings::cut(after, ".");
		const (name, more) = strings::cut(after, ", \"");
		const (digits, more) = strings::cut(more, "\", x86.");
		const (_, more) = strings::cut(more, ")");
		rest = more;
		append(out, form {
			name = name,
			number = constant(numbers, name)?,
			digits = digits,
		})!;
	};
	return out;
};

export fn number(x86: str, name: str) (u32 | unclear) = {
	const numbers = constants(x86);
	defer free(numbers);
	return constant(numbers, name);
};

export fn find(all: []form, name: str) (*form | unclear) = {
	for (let f &.. all) {
		if (f.name == name) return f;
	};
	return name: unclear;
};
