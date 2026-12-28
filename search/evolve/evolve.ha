// Lets the compiler improve itself: hunt in its own code, rebuild it with what was found, keep what pays.
use bufio;
use fmt;
use fs;
use io;
use os;
use search::contract;
use search::learned;
use search::machine;
use search::pool;
use search::prover;
use search::rule;
use search::source;
use strings;
use time;

export type options = struct {
	root: str, // the tree whose compiler and bench/ are read
	seed: str, // the compiler to start from
	work: str,
	seconds: i64,
	workers: size,
	event: str, // how perf names an event, with {} for the name
};

export type refused = !(failed | source::unclear | pool::lost | pool::failed);

fn say(began: time::instant, what: str) void = {
	const spent = time::diff(began, time::now(time::clock::MONOTONIC)): i64;
	fmt::printfln("{:5} s  {}", (spent + 500 * time::MILLISECOND) / time::SECOND, what)!;
	bufio::flush(os::stdout)!;
};

fn events(event: str) str = {
	const cycles = strings::replace(event, "{}", "cycles")!;
	const instructions = strings::replace(event, "{}", "instructions")!;
	return strings::join(",", cycles, instructions)!;
};

fn prepare(o: *options) (site | failed) = {
	const files = source::load(o.root)?;
	const core = source::get(files, "core") as str;
	let s = site {
		work = o.work,
		files = files,
		core = core,
		events = events(o.event),
		...
	};
	const none = learned::table { ... };
	s.plain = bundled(&s, &none, void);
	return s;
};

type missing = struct { number: u32, name: str, count: u64 };

// How often each instruction that the model does not know stands in the compiler.
fn unknown(forms: []source::form, ops: []learned::op, t: *learned::table, label: u32) void = {
	let all: []missing = [];
	defer free(all);
	for (let o .. ops) {
		// A label is a place and not an instruction.
		if (o.kind == label || learned::get(t, o.kind) is *rule::kind) continue;
		let at: (void | size) = void;
		for (let i = 0z; i < len(all); i += 1) {
			if (all[i].number == o.kind) at = i;
		};
		match (at) {
		case let i: size => all[i].count += 1;
		case void =>
			let name = "?";
			for (let f .. forms) {
				if (f.number == o.kind) {
					name = f.name;
					break;
				};
			};
			append(all, missing { number = o.kind, name = name, count = 1 })!;
		};
	};
	fmt::println("instructions the search does not know, by how often they stand in the compiler:")!;
	for (let left = len(all); left > 0; left -= 1) {
		let top = 0z;
		for (let i = 1z; i < len(all); i += 1) {
			if (all[i].count > all[top].count) top = i;
		};
		fmt::printfln("{:7} {}", all[top].count, all[top].name)!;
		delete(all[top]);
	};
};

export fn run(o: options) (void | refused) = {
	const began = time::now(time::clock::MONOTONIC);
	// Without a prover nothing would be found, and nobody would know why.
	let p = prover::new(1000);
	const answers = prover::ready(&p);
	prover::finish(&p);
	if (!answers) return ("z3 does not answer": broken): failed;

	const s = prepare(&o)?;
	const x86 = source::names(s.files);
	defer free(x86);
	const forms = source::forms(x86, source::get(s.files, "x86/forms") as str)?;
	const label = source::number(x86, "label")?;
	let table = base(forms)?;
	const start = generate(&s, o.seed, &table, "start")?;
	let tool = start.tool;
	let bytes = start.bytes;
	let weight = start.weight;
	const (ops, own) = stream(&s, tool, o.root)?;
	say(began, fmt::asprintf("{} of {} instructions known, {} in use. start: {} bytes, {} instructions, {} cycles",
		len(table.kinds), len(forms), len(ops), bytes, weight.instructions, weight.cycles)!);
	unknown(forms, ops[..own], &table, label);

	let seen = memory { ... };
	for (let number = 1; time::diff(began, time::now(time::clock::MONOTONIC)) < o.seconds * time::SECOND; number += 1) {
		const settled = learned::settle(&table, ops, label);
		const some = windows(settled.ops, &table);
		learned::discard(settled);
		const found = match (round(&seen, some, &table, o.workers)) {
		case let f: outcome => yield f;
		case let j: pool::lost => return j;
		case let e: pool::failed => return e;
		};
		const trial = learned::paying(learned::learn(&table, found.offers), ops, label);
		say(began, fmt::asprintf("round {}: {} new windows, {} proven finds, {} rules pay",
			number, found.new, len(found.offers), len(trial.rules))!);
		free(found.offers);
		for (let c .. some) free(c.window);
		free(some);

		const got = match (generate(&s, tool, &trial, "trial")) {
		case let g: generation => yield g;
		case let e: broken =>
			const at = path(&s, "broken.sn");
			source::write(at, strings::toutf8(learned::text(&trial)), 0o644)?;
			return (fmt::asprintf("a proven rule breaks the compiler: {}. The table is in {}", e: str, at)!: broken): failed;
		case let e: failed => return e;
		};
		const product = got.bytes: f64 * got.weight.instructions: f64;
		if (product >= bytes: f64 * weight.instructions: f64 * 0.9995) {
			say(began, fmt::asprintf("  {} bytes, {} instructions, {} cycles: no better",
				got.bytes, got.weight.instructions, got.weight.cycles)!);
			break;
		};
		table = trial;
		bytes = got.bytes;
		weight = got.weight;
		const best = path(&s, fmt::asprintf("best{}", number)!);
		match (os::rename(got.tool, best)) {
		case void => void;
		case let e: fs::error => return (fmt::asprintf("{}: {}", best, fs::strerror(e))!: unstarted): failed;
		};
		tool = best;
		source::write(path(&s, "learned.sn"), strings::toutf8(learned::text(&table)), 0o644)?;
		say(began, fmt::asprintf("  {} bytes, {} instructions, {} cycles", bytes, weight.instructions, weight.cycles)!);
	};
	report(&table, ops, label);
	fmt::printfln("{} to {} bytes, {} to {} instructions, {} to {} cycles. {}",
		start.bytes, bytes, start.weight.instructions, weight.instructions,
		start.weight.cycles, weight.cycles, tool)!;
};
