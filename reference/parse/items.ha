use reference::lex;
use reference::tree;
use sort;
use strings;

// The group of a call, a shape or a value: items with or without names, `name = item`.
fn items(p: *parser, item: *reader) ([]tree::item | tree::refused) = {
	need(p, lex::kind::OPEN_GROUP)?;
	let out: []tree::item = [];
	const head = open_list(p);
	for (more(p, lex::kind::CLOSE_GROUP)?) {
		let name = "";
		if (at(p, lex::kind::SMALL) && ahead(p, 1).kind == lex::kind::EQUALS) {
			name = next(p).value as str;
			next(p);
		};
		append(out, tree::item { name = name, value = item(p)? })!;
		separator(p, lex::kind::CLOSE_GROUP)?;
	};
	close_list(p, head);
	if (twice(out)) {
		return tree::refuse(tree::code::GROUP_TWICE, "a name is given twice", out[len(out) - 1].value.at);
	};
	for (let i = 1z; i < len(out); i += 1) {
		if (out[i - 1].name != "" && out[i].name == "") {
			return tree::refuse(tree::code::GROUP_ORDER, "named parts come after unnamed ones", out[len(out) - 1].value.at);
		};
	};
	return out;
};

fn twice(found: []tree::item) bool = {
	let names: []str = [];
	defer free(names);
	for (let i .. found) {
		if (i.name != "") {
			append(names, i.name)!;
		};
	};
	sort::sort(names, size(str), &order)!;
	for (let i = 1z; i < len(names); i += 1) {
		if (names[i - 1] == names[i]) return true;
	};
	return false;
};

fn order(a: const *opaque, b: const *opaque) int = strings::compare(*(a: const *str), *(b: const *str));
