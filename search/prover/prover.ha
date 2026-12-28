// The only door to the prover: one z3 process, spoken to in SMT-LIB and kept for the next question.
// Everything that is not a clear "unsat" is "not proven".
use bytes;
use fmt;
use io;
use memio;
use os;
use os::exec;
use search::word;
use strings;
use time;
use unix::poll;
use unix::signal;

export type verdict = enum u8 { PROVEN, REFUTED, UNKNOWN };

// What z3 says, one line each.
type answer = enum u8 { UNSAT, SAT, UNDECIDED, END, OTHER };

export type running = struct { process: exec::process, to: io::file, from: io::file };

export type prover = struct {
	z3: (void | running),
	millis: u32,
	out: memio::stream,
	in: []u8, // read and not yet looked at
};

export fn new(millis: u32) prover = prover {
	z3 = void,
	millis = millis,
	out = memio::dynamic(),
	...
};

export fn finish(p: *prover) void = {
	stop(p);
	io::close(&p.out)!;
	free(p.in);
};

fn stop(p: *prover) void = {
	match (p.z3) {
	case void => void;
	case let z: running =>
		io::close(z.to): void;
		io::close(z.from): void;
		exec::sig(z.process, signal::sig::KILL): void;
		match (exec::wait(&z.process)) {
		case let e: exec::error =>
			fmt::errorfln("search: z3 is not collected: {}", exec::strerror(e))!;
		case exec::status => void;
		};
	};
	p.z3 = void;
	p.in = p.in[..0];
};

export type failed = !(exec::error | io::error | nomem);

fn start(p: *prover) (running | failed) = {
	signal::ignore(signal::sig::PIPE); // a dead z3 shows as an error of the write
	const (read, to) = exec::pipe();
	const (from, write) = exec::pipe();
	defer io::close(read): void;
	defer io::close(write): void;
	let kept = false;
	defer if (!kept) {
		io::close(to): void;
		io::close(from): void;
	};
	const cmd = exec::cmd("z3", "-in")?;
	exec::addfile(&cmd, os::stdin_file, read)?;
	exec::addfile(&cmd, os::stdout_file, write)?;
	const z = running { process = exec::start(&cmd)?, to = to, from = from };
	kept = true;
	p.z3 = z;
	return z;
};

fn parse(line: []u8) answer = {
	const words: [4](str, answer) = [
		("unsat", answer::UNSAT),
		("sat", answer::SAT),
		("unknown", answer::UNDECIDED),
		("end", answer::END),
	];
	for (let w .. words) {
		if (bytes::equal(line, strings::toutf8(w.0))) return w.1;
	};
	return answer::OTHER;
};

// The next line, or void when z3 is gone or has not spoken by the deadline.
fn line(p: *prover, z: running, deadline: time::instant) (answer | void) = {
	for (true) {
		match (bytes::index(p.in, '\n')) {
		case let at: size =>
			const got = parse(p.in[..at]);
			if (got == answer::OTHER) {
				fmt::errorfln("search: z3 said {}", strings::fromutf8(p.in[..at]): str)!;
			};
			delete(p.in[..at + 1]);
			return got;
		case void => void;
		};
		const left = time::diff(time::now(time::clock::MONOTONIC), deadline);
		if (left <= 0) return;
		let fds = [poll::pollfd { fd = z.from, events = poll::event::POLLIN, ... }];
		match (poll::poll(fds, left)) {
		case let n: uint =>
			if (n == 0) return;
		case poll::error => return;
		};
		let chunk: [256]u8 = [0...];
		match (io::read(z.from, chunk)) {
		case let n: size => append(p.in, chunk[..n]...)!;
		case => return;
		};
	};
};

fn exchange(p: *prover) verdict = {
	const z = match (p.z3) {
	case let z: running => yield z;
	case void =>
		yield match (start(p)) {
		case let z: running => yield z;
		case failed =>
			fmt::errorln("search: z3 does not start")!;
			return verdict::UNKNOWN;
		};
	};
	if (io::writeall(z.to, memio::buffer(&p.out)) is io::error) {
		stop(p);
		return verdict::UNKNOWN;
	};
	// Its own timeout comes first; this one is for a process that no longer keeps it.
	const grace = (p.millis * 3 + 10000): i64 * time::MILLISECOND;
	const deadline = time::add(time::now(time::clock::MONOTONIC), grace);
	let said = verdict::UNKNOWN;
	for (let lines = 0z; true; lines += 1) {
		match (line(p, z, deadline)) {
		case void => break;
		case let a: answer =>
			switch (a) {
			case answer::END => return said;
			case answer::UNSAT => said = if (lines == 0) verdict::PROVEN else verdict::UNKNOWN;
			case answer::SAT => said = if (lines == 0) verdict::REFUTED else verdict::UNKNOWN;
			case answer::UNDECIDED => said = verdict::UNKNOWN;
			case answer::OTHER => break; // an assertion may be missing
			};
		};
	};
	stop(p);
	return verdict::UNKNOWN;
};

// Whether the goals follow from the assumptions, all of them places in the graph.
export fn check(p: *prover, graph: []word::node, assume: []u64, goals: []u64) verdict = {
	memio::reset(&p.out);
	question(&p.out, graph, assume, goals, p.millis)!;
	return exchange(p);
};

// Whether there is a z3 that answers at all.
export fn ready(p: *prover) bool = {
	const graph: [1]word::node = [word::truth { value = true }];
	return check(p, graph, [], [0]) == verdict::PROVEN;
};
