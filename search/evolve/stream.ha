// The instructions of the compiler and of the programs in bench/ with their values, before any rule.
use fmt;
use search::learned;
use search::source;
use search::spawn;
use strconv;
use strings;

// How often the instructions of a small program count, which spends its time in a few loops.
def LOOPS = 6z;

fn parsed(out: *[]learned::op, raw: []u8) (void | broken) = {
	const text = strings::fromutf8_unsafe(raw);
	const lines = strings::tokenize(text, "\n");
	for (let line => strings::next_token(&lines)) {
		if (line == "") continue;
		const (kind, value) = strings::cut(line, " ");
		match (strconv::stou32(kind)) {
		case let k: u32 =>
			match (strconv::stoi64(value)) {
			case let v: i64 => append(out, learned::op { kind = k, value = v })!;
			case => return "a value that is not a number": broken;
			};
		case => return "a kind that is not a number": broken;
		};
	};
};

fn dump(s: *site, tool: str, given: []u8, out: *[]learned::op, times: size) (void | failed) = {
	const got = match (spawn::run([tool, "steps", "-"], spawn::options { input = given, limit = void, ... })) {
	case spawn::late => abort("no limit was set");
	case let o: spawn::outcome => yield o;
	case let e: spawn::failed => return (fmt::asprintf("{}: {}", tool, spawn::say(e))!: unstarted): failed;
	};
	defer spawn::release(got);
	if (!spawn::succeeded(&got)) return strings::dup(strings::fromutf8_unsafe(got.errors))!: broken;
	const start = len(*out);
	parsed(out, got.output)?;
	const end = len(*out);
	for (let i = 1z; i < times; i += 1) {
		let again = alloc(out[start..end]...)!;
		append(out, again...)!;
		free(again);
	};
};

// Also how many of them are the compiler's own, which come first.
fn stream(s: *site, tool: str, root: str) (([]learned::op, size) | failed) = {
	const none = learned::table { ... };
	const given = bundled(s, &none);
	defer free(given);
	const dumper = compile(s, tool, given, "dump")?;

	let out: []learned::op = [];
	dump(s, dumper, s.plain, &out, 1)?;
	const own = len(out);
	const bench = strings::join("/", root, "bench")!;
	const entries = source::listed(bench)?;
	for (let e .. entries) {
		if (!strings::hassuffix(e.name, ".sn")) continue;
		const program = source::read(strings::join("/", bench, e.name)!)?;
		const bundled = source::bundle([], strings::fromutf8_unsafe(program), s.files);
		defer free(bundled);
		dump(s, dumper, bundled, &out, LOOPS)?;
	};
	return (out, own);
};
