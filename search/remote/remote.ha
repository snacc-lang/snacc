// `search evolve` on a remote x86-64 machine, and its learned.sn back into the tree.
use errors;
use fmt;
use fs;
use io;
use os;
use os::exec;
use search::source;
use shlex;
use strings;
use memio;

export type failed = !(exec::error | io::error | fs::error | source::failed | nomem | ended);

// Something there or on the way did not work.
export type ended = !str;

export type options = struct {
	tree: str,
	host: str,
	dir: str, // the workspace there, from the home directory
	passed: [](str, str), // what evolve takes from the environment
};

// What evolve reads, and the program that does it.
const carried: [_]str = ["bin/snacc", "bin/search", "bench", "compiler"];

fn no(what: str) failed = (what: ended): failed;

fn quoted(s: str) str = {
	const out = memio::dynamic();
	shlex::quote(&out, s)!;
	return memio::string(&out)!;
};

fn start(argv: []str, input: (io::file | exec::nullfd | void), output: (io::file | void)) (exec::process | failed) = {
	const cmd = match (exec::cmd(argv[0], argv[1..]...)) {
	case let c: exec::command => yield c;
	case let e: exec::error => return e;
	case nomem => return nomem;
	};
	match (input) {
	case let f: io::file => exec::addfile(&cmd, os::stdin_file, f)?;
	case exec::nullfd => exec::addfile(&cmd, os::stdin_file, exec::nullfd)?;
	case void => void;
	};
	match (output) {
	case let f: io::file => exec::addfile(&cmd, os::stdout_file, f)?;
	case void => void;
	};
	match (exec::start(&cmd)) {
	case let p: exec::process => return p;
	case let e: exec::error => return e;
	};
};

fn finished(p: exec::process) (bool | failed) = {
	const status = match (exec::wait(&p)) {
	case let s: exec::status => yield s;
	case let e: exec::error => return e;
	};
	return exec::check(&status) is void;
};

// What a command there prints. ssh shows its own errors.
fn asked(host: str, command: str) ([]u8 | failed) = {
	const (read, write) = exec::pipe();
	defer io::close(read): void;
	const child = start(["ssh", host, command], void, write);
	io::close(write)?;
	const child = child?;
	const got = io::drain(read)?;
	if (!finished(child)?) return no(fmt::asprintf("{}: '{}' failed", host, command)!);
	return got;
};

fn carry(tree: str, host: str, to: str) (void | failed) = {
	const (read, write) = exec::pipe();
	let argv: []str = ["tar", "-C", tree, "-cf", "-"];
	let all = alloc(argv...)!;
	defer free(all);
	append(all, carried...)!;
	const pack = start(all, void, write);
	io::close(write)?;
	const pack = pack?;
	const unpack = start(["ssh", host, fmt::asprintf("tar -C {} -xf -", quoted(to))!], read, void);
	io::close(read)?;
	const unpack = unpack?;
	const sent = finished(pack)?;
	const got = finished(unpack)?;
	if (!sent || !got) return no(fmt::asprintf("{} did not arrive on {}", tree, host)!);
};

export fn run(o: options) (void | failed) = {
	for (let c .. carried) {
		const at = strings::join("/", o.tree, c)!;
		defer free(at);
		if (!os::exists(at)) return no(fmt::asprintf("{} has no {}, run ./build and make there first", o.tree, c)!);
	};
	const top = quoted(o.dir);
	// A directory of its own for every run: nothing that is there already gets touched.
	const made = asked(o.host, fmt::asprintf("mkdir -p {0} && mktemp -d {0}/run.XXXXXXXX", top)!)?;
	const there = strings::trim(strings::fromutf8(made)!);
	fmt::printfln("searching in {}:{}", o.host, there)!;
	carry(o.tree, o.host, there)?;
	const given = memio::dynamic();
	for (let p .. o.passed) {
		fmt::fprintf(&given, "{}={} ", p.0, quoted(p.1))!;
	};
	// With a terminal of its own the search stops there when this stops here.
	const command = fmt::asprintf("cd {} && exec env {}bin/search evolve bin/snacc work",
		quoted(there), memio::string(&given)!)!;
	const child = start(["ssh", "-tt", o.host, command], exec::nullfd, void)?;
	if (!finished(child)?) {
		return no(fmt::asprintf("the search failed, see above. What it left is in {}:{}/work", o.host, there)!);
	};
	const found = quoted(strings::concat(there, "/work/learned.sn")!);
	const test = start(["ssh", o.host, fmt::asprintf("test -e {}", found)!], void, void)?;
	if (!finished(test)?) return no("the search found nothing that pays, learned.sn stays as it was");
	const text = asked(o.host, fmt::asprintf("cat {}", found)!)?;
	const target = strings::join("/", o.tree, "compiler/learned.sn")!;
	const new = strings::join("/", o.tree, "compiler/learned.new")!;
	source::write(new, text, 0o644)?;
	os::rename(new, target)?;
	fmt::printfln("{}: {} bytes. ./build takes them in.", target, len(text))!;
};
