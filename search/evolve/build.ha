// Building the compiler with a table by itself, and weighing what comes out.
use fmt;
use io;
use search::learned;
use search::source;
use search::spawn;
use strconv;
use strings;
use time;

export type failed = !(source::failed | unstarted | broken | unmeasured);

// A tool could not be run.
export type unstarted = !str;

// The compiler that was built does not work.
export type broken = !str;

// perf gave no count.
export type unmeasured = !str;

type site = struct {
	work: str,
	files: source::files,
	core: str,
	events: str,
	plain: []u8, // the compiler with nothing learned: the work every generation is weighed on
};

fn path(s: *site, name: str) str = strings::join("/", s.work, name)!;

// The source of the compiler under a table, or with another main.
fn bundled(s: *site, table: *learned::table, main: (void | str)) []u8 = {
	const text = learned::text(table);
	const all = source::with(s.files, "learned", text);
	defer free(all);
	const main = match (main) {
	case let m: str => yield m;
	case void => yield source::get(all, "main") as str;
	};
	return source::bundle(all, main, s.core);
};

// Runs a tool on what it is given and keeps what it writes as a program.
fn compile(s: *site, tool: str, given: []u8, name: str) (str | failed) = {
	const got = match (spawn::run([tool], spawn::options {
		input = given,
		limit = 20 * time::SECOND,
		...
	})) {
	case spawn::late => return ("ran for 20 seconds": broken): failed;
	case let o: spawn::outcome => yield o;
	case let e: spawn::failed => return (fmt::asprintf("{}: {}", tool, spawn::say(e))!: unstarted): failed;
	};
	defer spawn::release(got);
	if (!spawn::succeeded(&got)) {
		const said: []u8 = if (len(got.errors) > 200) got.errors[..200] else got.errors;
		return (fmt::asprintf("{}: {}", tool, strings::fromutf8_unsafe(said))!: broken): failed;
	};
	const out = path(s, name);
	source::write(out, got.output, 0o755)?;
	return out;
};

type weight = struct { instructions: u64, cycles: u64 };

fn counted(line: []u8) (u64 | unmeasured) = {
	const text = strings::fromutf8_unsafe(line);
	const (number, _) = strings::cut(text, ",");
	match (strconv::stou64(number)) {
	case let n: u64 => return n;
	case => return strings::dup(text)!: unmeasured;
	};
};

// The last two lines of what perf says: cycles, then instructions.
fn counts(said: []u8) (weight | unmeasured) = {
	const text = strings::trim(strings::fromutf8_unsafe(said));
	const lines = strings::split(text, "\n")!;
	defer free(lines);
	if (len(lines) < 2) return strings::dup(text)!: unmeasured;
	return weight {
		cycles = counted(strings::toutf8(lines[len(lines) - 2]))?,
		instructions = counted(strings::toutf8(lines[len(lines) - 1]))?,
	};
};

// Instructions, and the least cycles of several runs.
fn weigh(s: *site, tool: str) (weight | failed) = {
	let best: (void | weight) = void;
	for (let i = 0; i < 7; i += 1) {
		const got = match (spawn::run(["taskset", "-c", "1", "perf", "stat", "-x,", "-e", s.events, tool], spawn::options {
			input = s.plain,
			quiet = true,
			limit = void,
		})) {
		case spawn::late => abort("no limit was set");
		case let o: spawn::outcome => yield o;
		case let e: spawn::failed => return (fmt::asprintf("taskset and perf: {}", spawn::say(e))!: unstarted): failed;
		};
		defer spawn::release(got);
		const w = counts(got.errors)?;
		match (best) {
		case void => best = w;
		case let b: weight =>
			best = weight { instructions = w.instructions, cycles = if (b.cycles < w.cycles) b.cycles else w.cycles };
		};
	};
	return best as weight;
};

type generation = struct { tool: str, bytes: u64, weight: weight };

fn same_bytes(a: str, b: str) (bool | source::failed) = {
	const x = source::read(a)?, y = source::read(b)?;
	defer free(x);
	defer free(y);
	if (len(x) != len(y)) return false;
	for (let i = 0z; i < len(x); i += 1) {
		if (x[i] != y[i]) return false;
	};
	return true;
};

// Build the compiler with this table by itself, check it reproduces itself, and weigh it.
fn generate(s: *site, tool: str, table: *learned::table, name: str) (generation | failed) = {
	const given = bundled(s, table, void);
	defer free(given);
	const one = compile(s, tool, given, fmt::asprintf("{}.1", name)!)?;
	const two = compile(s, one, given, fmt::asprintf("{}.2", name)!)?;
	const three = compile(s, two, given, fmt::asprintf("{}.3", name)!)?;
	if (!same_bytes(two, three)?) return "does not reproduce itself": broken;
	const program = source::read(two)?;
	defer free(program);
	return generation { tool = two, bytes = len(program): u64, weight = weigh(s, two)? };
};
