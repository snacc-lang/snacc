// The compiler, changed to ruin what is dead after each instruction.
use ascii;
use fmt;
use io;
use memio;
use search::machine;
use search::machine::{places};
use search::source;
use sort;
use sort::cmp;
use strings;

export type failed = !(source::unclear | changed);

// A line that was to be replaced is not there exactly once.
export type changed = !str;

// Moving a number into a register leaves the flags alone, so their ruin comes last.
def RUIN_A = "48C7C05D5D5D5D";
def RUIN_C = "48C7C15D5D5D5D";
def RUIN_F = "4885E4";

fn ruins(dead: places) str = {
	const a = if (dead & places::A != 0) RUIN_A else "";
	const c = if (dead & places::C != 0) RUIN_C else "";
	const f = if (dead & places::F != 0) RUIN_F else "";
	return strings::concat(a, c, f)!;
};

fn replaced(text: str, old: str, new: str) (str | changed) = {
	const (before, after) = strings::cut(text, old);
	if (len(before) == len(text)) return old: changed;
	const (again, _) = strings::cut(after, old);
	if (len(again) != len(after)) return old: changed;
	return strings::concat(before, new, after)!;
};

type after = struct { number: u32, digits: str };

// The plain compiler's table of forms and layout, made to ruin, and nothing learned, since what is
// promised is about the plain instructions.
export fn poisoned(all: source::files) (source::files | failed) = {
	const x86 = source::get(all, "x86") as str;
	const forms = source::forms(x86, source::get(all, "x86/forms") as str)?;
	defer free(forms);
	let table = source::get(all, "x86/forms") as str;
	let behind: []after = [];
	defer free(behind);
	for (let p .. promises()) {
		const form = source::find(forms, p.name)?;
		switch (p.ruin) {
		case ruin::BEFORE_JUMP_ZERO =>
			table = before(table, form, "4885C0", "0F84", places::A | places::C)?;
		case ruin::BEFORE_JUMP =>
			table = before(table, form, "", "E9", places::C)?;
		case ruin::AFTER =>
			const dead = (places::A | places::C | places::F) & ~p.live;
			record(&behind, form.number, ruins(dead));
		case ruin::NEVER => void;
		};
	};
	const each = "loop i in 0..code.kinds.size() { encode!(code, code.kinds[i], code.values[i], short[i], turned[i]) }";
	const ruined = strings::concat(strings::sub(each, 0, len(each) - 2), ", loop c in ruin(code.kinds[i]) { code.image.push!(c) } }")!;
	// The ruin follows the value, so the layout has to count it, and a short jump has to reach over it.
	let image = source::get(all, "x86/image") as str;
	image = replaced(image, each, ruined)?;
	image = replaced(image, "sizes.push!(form.bytes.size() + rest_size)", "sizes.push!(form.bytes.size() + rest_size + ruin(i).size())")?;
	image = replaced(image, "distance < 128", "distance < 100")?;
	const image = strings::concat(image, function(behind))!;

	let out = source::with(all, "x86/forms", table);
	out = source::with(out, "x86/image", image);
	return source::with(out, "learned", "forms = \"\"\nrules = \"\"\n");
};

fn before(
	table: str,
	form: *source::form,
	front: str,
	back: str,
	dead: places,
) (str | changed) = {
	const whole = strings::concat(front, back)!;
	if (whole != form.digits) return form.name: changed;
	const old = fmt::asprintf("code.form!(x86.{}, \"{}\"", form.name, form.digits)!;
	const new = fmt::asprintf("code.form!(x86.{}, \"{}{}{}\"", form.name, front, ruins(dead), back)!;
	return replaced(table, old, new);
};

// Under one number the last promise counts, in the place of the first.
fn record(all: *[]after, number: u32, digits: str) void = {
	for (let a &.. *all) {
		if (a.number == number) {
			a.digits = digits;
			return;
		};
	};
	append(all, after { number = number, digits = digits })!;
};

fn low(s: str) str = ascii::strlower(s)!;

fn by_text(a: const *opaque, b: const *opaque) int = cmp::strs(a, b);

// `ruin`, which says for each kind of instruction what follows it.
fn function(behind: []after) str = {
	const out = memio::dynamic();
	fmt::fprint(&out, "\nruin = (kind: Int) -> Text {\n")!;
	let each: []str = [];
	defer free(each);
	for (let a .. behind) {
		if (a.digits == "") continue;
		fmt::fprintfln(&out, "    kind == {} => _ruin_{}", a.number, low(a.digits))!;
		let known = false;
		for (let d .. each) known ||= d == a.digits;
		if (!known) append(each, a.digits)!;
	};
	fmt::fprint(&out, "    \"\"\n}\n")!;
	sort::sort(each, size(str), &by_text)!;
	for (let d .. each) {
		fmt::fprintfln(&out, "_ruin_{} = x86.from_hex(\"{}\")", low(d), d)!;
	};
	return strings::fromutf8(memio::buffer(&out))!;
};
