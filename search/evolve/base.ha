// What the compiler starts with, read from its own table, and what may be used after each.
use fmt;
use search::contract;
use search::learned;
use search::machine;
use search::rule;
use search::source;
use strconv;
use strings;

// The instructions that these bytes are, the last one with a value of this kind, or void.
fn read(code: []u8, takes: machine::takes) ([]machine::id | void) = {
	if (len(code) == 0) {
		if (takes != machine::takes::NONE) return;
		return [];
	};
	if (takes != machine::takes::NONE) {
		for (let id .. machine::valued(takes)) {
			if (begins(code, id) && len(machine::bytes(machine::get(id))) == len(code)) {
				return alloc([id])!;
			};
		};
	};
	for (let id .. machine::plain()) {
		if (!begins(code, id)) continue;
		match (read(code[len(machine::bytes(machine::get(id)))..], takes)) {
		case void => void;
		case let more: []machine::id =>
			insert(more[0], id)!;
			return more;
		};
	};
};

fn begins(code: []u8, id: machine::id) bool = {
	const b = machine::bytes(machine::get(id));
	if (len(b) > len(code)) return false;
	for (let i = 0z; i < len(b); i += 1) {
		if (b[i] != code[i]) return false;
	};
	return true;
};

fn from_hex(digits: str) []u8 = {
	let out: []u8 = [];
	for (let i = 0z; i + 1 < len(digits); i += 2) {
		append(out, strconv::stou8(strings::sub(digits, i, i + 2), strconv::base::HEX)!)!;
	};
	return out;
};

fn base(forms: []source::form, first: u32) (learned::table | source::unclear) = {
	let t = learned::table { first = first, ... };
	for (let p .. contract::promises()) {
		const form = source::find(forms, p.name)?;
		const code = from_hex(form.digits);
		defer free(code);
		match (read(code, p.takes)) {
		case void =>
			fmt::printfln("the model does not know {}: {}", p.name, form.digits)!;
		case let got: []machine::id =>
			const kind = rule::kind { code = got, takes = p.takes, live = p.live };
			match (learned::get(&t, form.number)) {
			case void => append(t.kinds, learned::entry { number = form.number, kind = kind })!;
			case let old: *rule::kind => *old = kind;
			};
		};
	};
	return t;
};
