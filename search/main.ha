// The search for better machine code. `search` alone says how it is used.
use fmt;
use fs;
use os;
use search::contract;
use search::count;
use search::evolve;
use search::pool;
use search::remote;
use search::source;
use search::spawn;
use strconv;
use strings;
use time;
use path;

type command = enum u8 { EVOLVE, RUN, CONTRACT, MEASURE };
type flag = enum u8 { HOST, DIR, RUNS };

const commands: [_](str, command) = [
	("evolve", command::EVOLVE), ("run", command::RUN),
	("contract", command::CONTRACT), ("measure", command::MEASURE),
];
const flags: [_](str, flag) = [("--host", flag::HOST), ("--dir", flag::DIR), ("--runs", flag::RUNS)];

def USAGE = "usage:
  search evolve COMPILER WORK            SECONDS, WORKERS and EVENT from the environment
  search run [TREE] [--host H] [--dir D] or SNACC_HOST and SNACC_DIR
  search contract COMPILER OUT
  search measure COMPILER... [--runs N]";

fn usage(what: str) never = fmt::fatalf("search: {}\n{}", what, USAGE);

type line = struct { words: []str, host: (void | str), dir: (void | str), runs: (void | str) };

fn parse(args: []str) line = {
	let l = line { host = void, dir = void, runs = void, ... };
	for (let i = 0z; i < len(args); i += 1) {
		if (!strings::hasprefix(args[i], "--")) {
			append(l.words, args[i])!;
			continue;
		};
		const (name, joined) = strings::cut(args[i], "=");
		let which: (void | flag) = void;
		for (let f .. flags) {
			if (f.0 == name) which = f.1;
		};
		let value = joined;
		if (value == "") {
			if (i + 1 == len(args)) usage("a flag without a value");
			i += 1;
			value = args[i];
		};
		match (which) {
		case void => usage("an unknown flag");
		case let f: flag =>
			switch (f) {
			case flag::HOST => l.host = value;
			case flag::DIR => l.dir = value;
			case flag::RUNS => l.runs = value;
			};
		};
	};
	return l;
};

// The tree this program was built in: it stands in its bin/.
fn root() str = {
	const exe = os::readlink("/proc/self/exe")!;
	const buf = path::init(exe)!;
	path::pop(&buf);
	path::pop(&buf);
	return strings::dup(path::string(&buf))!;
};

// os::realpath answers in one buffer for all, so what is kept is a copy.
fn absolute(path: str) str = {
	match (os::realpath(path)) {
	case let p: str => return strings::dup(p)!;
	case let e: fs::error => fmt::fatalf("search: {}: {}", path, fs::strerror(e));
	};
};

fn number(name: str, fallback: u64) u64 = {
	match (os::getenv(name)) {
	case void => return fallback;
	case let s: str =>
		match (strconv::stou64(s)) {
		case let n: u64 => return n;
		case => fmt::fatalf("search: {} has to be a number, not '{}'", name, s);
		};
	};
};

fn evolved(l: *line) void = {
	if (len(l.words) != 2) usage("evolve takes a compiler and a directory for its work");
	const work = l.words[1];
	match (os::mkdirs(work, 0o755)) {
	case void => void;
	case let e: fs::error => fmt::fatalf("search: {}: {}", work, fs::strerror(e));
	};
	const workers = number("WORKERS", 6): size;
	if (workers == 0) usage("WORKERS has to be at least 1");
	match (evolve::run(evolve::options {
		root = root(),
		seed = absolute(l.words[0]),
		work = absolute(work),
		seconds = number("SECONDS", 3600): i64,
		workers = workers,
		event = os::tryenv("EVENT", "{}:u"),
	})) {
	case void => void;
	case let e: evolve::refused => explain(e);
	};
};

fn explain(e: evolve::refused) never = {
	match (e) {
	case let f: evolve::failed =>
		match (f) {
		case let b: evolve::broken => fmt::fatalf("search: {}", b: str);
		case let u: evolve::unmeasured => fmt::fatalf("search: perf did not count: {}", u: str);
		case let u: evolve::unstarted => fmt::fatalf("search: {}", u: str);
		case let e: source::failed => fmt::fatalf("search: {}", source::say(e));
		};
	case let e: source::unclear => fmt::fatalf("search: the compiler does not say {}", e: str);
	case let j: pool::lost => fmt::fatalf("search: a worker ended before it answered job {}", j: size);
	case let e: pool::failed => fmt::fatalf("search: the workers: {}", pool::say(e));
	};
};

fn contracted(l: *line) void = {
	if (len(l.words) != 2) usage("contract takes a compiler and where to write the other one");
	const files = match (source::load(root())) {
	case let f: source::files => yield f;
	case let e: source::failed => fmt::fatalf("search: {}", source::say(e));
	};
	const changed = match (contract::poisoned(files)) {
	case let f: source::files => yield f;
	case let e: contract::changed => fmt::fatalf("search: the compiler no longer has: {}", e: str);
	case let e: source::unclear => fmt::fatalf("search: the compiler does not say {}", e: str);
	};
	const given = source::bundle(changed, source::get(changed, "main") as str, source::get(changed, "core") as str);
	const got = match (spawn::run([absolute(l.words[0])], spawn::options { input = given, limit = 20 * time::SECOND, ... })) {
	case let o: spawn::outcome => yield o;
	case spawn::late => fmt::fatal("search: the compiler ran for 20 seconds");
	case let e: spawn::failed => fmt::fatalf("search: {}: {}", l.words[0], spawn::say(e));
	};
	if (!spawn::succeeded(&got)) fmt::fatal(strings::fromutf8_unsafe(got.errors));
	match (source::write(l.words[1], got.output, 0o755)) {
	case void => void;
	case let e: source::failed => fmt::fatalf("search: {}", source::say(e));
	};
};

fn measured(l: *line) void = {
	if (len(l.words) == 0) usage("measure takes compilers");
	let runs = 9z;
	match (l.runs) {
	case void => void;
	case let s: str =>
		match (strconv::stoz(s)) {
		case let n: size => runs = n;
		case => usage("--runs has to be a number");
		};
	};
	if (runs < 1) usage("--runs has to be at least 1");
	match (count::run(count::options {
		root = root(),
		compilers = l.words,
		runs = runs,
		event = os::tryenv("EVENT", "{}:u"),
	})) {
	case void => void;
	case let e: count::unmeasured => fmt::fatalf("search: {}", e: str);
	case let e: source::failed => fmt::fatalf("search: {}", source::say(e));
	case let e: spawn::failed => fmt::fatalf("search: taskset and perf: {}", spawn::say(e));
	};
};

fn ran(l: *line) void = {
	if (len(l.words) > 1) usage("run takes one tree");
	const host = match (l.host) {
	case let h: str => yield h;
	case void => yield os::tryenv("SNACC_HOST", "");
	};
	if (host == "") usage("no host to search on: give --host or set SNACC_HOST");
	let passed: [](str, str) = [];
	for (let name .. ["SECONDS", "WORKERS", "EVENT"]) {
		match (os::getenv(name)) {
		case let v: str => append(passed, (name: str, v))!;
		case void => void;
		};
	};
	match (remote::run(remote::options {
		tree = if (len(l.words) == 1) l.words[0] else root(),
		host = host,
		dir = match (l.dir) {
			case let d: str => yield d;
			case void => yield os::tryenv("SNACC_DIR", ".cache/snacc-spike");
		},
		passed = passed,
	})) {
	case void => void;
	case let e: remote::ended => fmt::fatalf("search: {}", e: str);
	case remote::failed => fmt::fatal("search: ssh, tar or a file failed");
	};
};

export fn main() void = {
	if (len(os::args) < 2) usage("which command?");
	let which: (void | command) = void;
	for (let c .. commands) {
		if (c.0 == os::args[1]) which = c.1;
	};
	const l = parse(os::args[2..]);
	match (which) {
	case void => usage("an unknown command");
	case let c: command =>
		switch (c) {
		case command::EVOLVE => evolved(&l);
		case command::RUN => ran(&l);
		case command::CONTRACT => contracted(&l);
		case command::MEASURE => measured(&l);
		};
	};
};
