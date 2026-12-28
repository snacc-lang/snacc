// The number and the bytes of every instruction, read from the compiler's own source.
use strings;

export type form = struct { name: str, number: u32, digits: str };

// The source does not say what was looked for.
export type unclear = !str;

// The alternatives that `name = A | B` lists, up to an empty line, with numbers that go on from what is there.
fn alternatives(out: *[]form, text: str, name: str) void = {
	const head = strings::concat("\n", name, " = ")!;
	defer free(head);
	const (_, after) = strings::cut(text, head);
	const (list, _) = strings::cut(after, "\n\n");
	const each = strings::tokenize(list, "|");
	for (let one => strings::next_token(&each)) {
		const name = strings::trim(one, ' ', '\n');
		append(out, form { name = name, number = len(*out): u32, digits = "" })!;
	};
};

// The steps, then what the machine has beside them, in the order of their numbers.
fn constants(x86: str) []form = {
	let out: []form = [];
	alternatives(&out, x86, "Step");
	alternatives(&out, x86, "Own");
	return out;
};

// How many instructions the compiler names itself. The learned ones come after them.
export fn count(x86: str) u32 = {
	const all = constants(x86);
	defer free(all);
	return len(all): u32;
};

// What says the numbers: the steps, and what the machine has beside them. The caller frees it.
export fn names(all: files) str = strings::concat(get(all, "step") as str, "\n", get(all, "x86") as str)!;

fn constant(all: []form, name: str) (u32 | unclear) = {
	for (let f .. all) {
		if (f.name == name) return f.number;
	};
	return name: unclear;
};

// Every `code.form!(x86.of(step.Name), "digits", x86.Tail)`.
export fn forms(x86: str, table: str) ([]form | unclear) = {
	const numbers = constants(x86);
	defer free(numbers);
	let out: []form = [];
	let rest = table;
	for (true) {
		const (_, after) = strings::cut(rest, "code.form!(");
		if (after == "") break;
		const (_, after) = strings::cut(after, "(");
		const (_, after) = strings::cut(after, ".");
		const (name, more) = strings::cut(after, "), \"");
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
