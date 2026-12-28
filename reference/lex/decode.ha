use encoding::utf8;
use reference::tree;

// Source bytes as characters. The judge in Python cannot read a file that is not UTF-8 at all.
fn decode(source: []u8) ([]rune | tree::refused) = {
	let runes: []rune = [];
	let d = utf8::decode(source);
	let at = tree::place { line = 1, column = 1 };
	for (true) {
		match (utf8::next(&d)) {
		case done => break;
		case let r: rune =>
			append(runes, r)!;
			if (r == '\n') {
				at = tree::place { line = at.line + 1, column = 1 };
			} else {
				at.column += 1;
			};
		case =>
			free(runes);
			return tree::refuse(tree::code::TEXT_SYMBOL, "this file is not UTF-8", at);
		};
	};
	return runes;
};

// Makes every line end a \n, in place, as reading a file as text does in Python. For whoever reads source files.
export fn newlines(source: []u8) []u8 = {
	let n = 0z;
	for (let i = 0z; i < len(source); i += 1) {
		if (source[i] != '\r') {
			source[n] = source[i];
		} else if (i + 1 < len(source) && source[i + 1] == '\n') {
			continue;
		} else {
			source[n] = '\n';
		};
		n += 1;
	};
	return source[..n];
};
