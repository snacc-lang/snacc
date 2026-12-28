// The size of each compiler, and the median cycles and instructions it takes to compile one source.
use fmt;
use io;
use os;
use search::source;
use search::spawn;
use sort;
use sort::cmp;
use strconv;
use strings;
use temp;

export type failed = !(source::failed | spawn::failed | unmeasured);

// Nothing could be counted.
export type unmeasured = !str;

export type options = struct {
	root: str,
	compilers: []str,
	runs: size,
	event: str,
};

type row = struct { bytes: size, cycles: []u64, instructions: []u64 };

fn no(what: str) failed = (what: unmeasured): failed;

// The highest core this process may use, which perf and the compiler are pinned to.
fn last_core() (str | failed) = {
	const status = source::read("/proc/self/status")?;
	const text = strings::fromutf8_unsafe(status);
	const (_, after) = strings::cut(text, "\nCpus_allowed_list:");
	const (list, _) = strings::cut(after, "\n");
	let core = strings::trim(list);
	for (let sep .. [",", "-"]) {
		const (_, last) = strings::rcut(core, sep);
		if (last != "") core = last;
		const (all, rest) = strings::rcut(core, sep);
		if (rest == "" && all != "") core = all;
	};
	match (strconv::stou(core)) {
	case uint => return strings::dup(core)!;
	case => return no("/proc/self/status does not say which cores may be used");
	};
};

// What one line of perf's report counts.
fn value(line: str) (u64 | failed) = {
	const (number, _) = strings::cut(line, ",");
	match (strconv::stou64(number)) {
	case let n: u64 => return n;
	case => return no(fmt::asprintf("perf did not count: {}", line)!);
	};
};

// Cycles and instructions of one run.
fn count(o: *options, core: str, compiler: str, given: []u8, report: str) ((u64, u64) | failed) = {
	const cycles = strings::replace(o.event, "{}", "cycles")!;
	const instructions = strings::replace(o.event, "{}", "instructions")!;
	const events = strings::join(",", cycles, instructions)!;
	const got = match (spawn::run(["taskset", "-c", core, "perf", "stat", "-x,", "-o", report, "-e", events, "--", compiler], spawn::options {
		input = given,
		quiet = true,
		limit = void,
	})) {
	case spawn::late => abort("no limit was set");
	case let g: spawn::outcome => yield g;
	case let e: spawn::failed => return e;
	};
	defer spawn::release(got);
	if (!spawn::succeeded(&got)) {
		return no(fmt::asprintf("{} under perf failed: {}", compiler, strings::fromutf8_unsafe(got.errors))!);
	};
	const written = source::read(report)?;
	defer free(written);
	let rows: []str = [];
	defer free(rows);
	const tok = strings::tokenize(strings::fromutf8_unsafe(written), "\n");
	for (let line => strings::next_token(&tok)) {
		if (line != "" && !strings::hasprefix(line, "#")) append(rows, line)!;
	};
	if (len(rows) != 2) return no(fmt::asprintf("perf did not count {}", events)!);
	return (value(rows[0])?, value(rows[1])?);
};

fn ascending(a: const *opaque, b: const *opaque) int = cmp::u64s(a, b);

fn median(all: []u64) u64 = {
	sort::sort(all, size(u64), &ascending)!;
	return all[(len(all) - 1) / 2];
};

export fn run(o: options) (void | failed) = {
	const core = last_core()?;
	// This tree's compiler without anything learned: the same work for every compiler.
	const files = source::load(o.root)?;
	const all = source::with(files, "learned", "forms = \"\"\nrules = \"\"\n");
	const given = source::bundle(all, source::get(all, "main") as str, source::get(all, "core") as str);
	const report = strings::concat(temp::dir(), "/snacc-count")!;
	let rows: []row = alloc([row { ... }...], len(o.compilers))!;
	// In turns, so that what else the machine does hits all of them alike.
	for (let i = 0z; i < o.runs; i += 1) {
		for (let c = 0z; c < len(o.compilers); c += 1) {
			const got = count(&o, core, o.compilers[c], given, report)?;
			append(rows[c].cycles, got.0)!;
			append(rows[c].instructions, got.1)!;
		};
	};
	os::remove(report): void;
	let wide = 0z;
	for (let c .. o.compilers) {
		if (len(c) > wide) wide = len(c);
	};
	fmt::printfln("{} runs on core {}, medians", o.runs, core)!;
	const name = fmt::mods { width = wide, alignment = fmt::alignment::LEFT, ... };
	fmt::printfln("{%}{:10}{:15}{:15}", "", &name, "bytes", "cycles", "instructions")!;
	for (let c = 0z; c < len(o.compilers); c += 1) {
		const program = source::read(o.compilers[c])?;
		defer free(program);
		fmt::printfln("{%}{:10}{:15}{:15}", o.compilers[c], &name, len(program),
			median(rows[c].cycles), median(rows[c].instructions))!;
	};
};
