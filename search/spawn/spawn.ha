// Runs a program to its end: what it reads, what it said, and how it ended.
use errors;
use fs;
use io;
use os;
use os::exec;
use temp;
use time;
use unix::poll;
use unix::signal;

export type failed = !(exec::error | io::error | fs::error | errors::error | poll::error | nomem);

export fn say(e: failed) str = {
	match (e) {
	case let e: exec::error => return exec::strerror(e);
	case let e: io::error => return io::strerror(e);
	case let e: fs::error => return fs::strerror(e);
	case let e: errors::error => return errors::strerror(e);
	case let e: poll::error => return poll::strerror(e);
	case nomem => return "out of memory";
	};
};

// It did not end in time, and was killed.
export type late = !void;

export type options = struct {
	input: []u8,
	quiet: bool, // whether what it writes is thrown away
	limit: (void | time::duration),
};

export type outcome = struct {
	status: exec::exit_status,
	output: []u8,
	errors: []u8,
};

export fn release(o: outcome) void = {
	free(o.output);
	free(o.errors);
};

export fn succeeded(o: *outcome) bool = match (o.status) {
case let code: exec::exited => yield code == 0;
case => yield false;
};

fn scratch(content: []u8) (io::file | failed) = {
	const file = temp::file(io::mode::RDWR, 0o600)?;
	io::writeall(file, content)?;
	io::seek(file, 0, io::whence::SET)?;
	return file;
};

// Its stderr comes through a pipe, whose end is also how the end of the program is seen.
export fn run(argv: []str, opt: options) (outcome | late | failed) = {
	const input = scratch(opt.input)?;
	defer io::close(input): void;
	const output = scratch([])?;
	defer io::close(output): void;
	const (read, write) = exec::pipe();
	defer io::close(read): void;

	const cmd = match (exec::cmd(argv[0], argv[1..]...)) {
	case let c: exec::command => yield c;
	case let e: exec::error =>
		io::close(write)?;
		return e;
	case nomem => return nomem;
	};
	exec::addfile(&cmd, os::stdin_file, input)?;
	if (opt.quiet) {
		exec::addfile(&cmd, os::stdout_file, exec::nullfd)?;
	} else {
		exec::addfile(&cmd, os::stdout_file, output)?;
	};
	exec::addfile(&cmd, os::stderr_file, write)?;
	const child = exec::start(&cmd);
	io::close(write)?;
	const child = child?;

	const deadline: (void | time::instant) = match (opt.limit) {
	case void => yield void;
	case let d: time::duration =>
		yield time::add(time::now(time::clock::MONOTONIC), d);
	};
	let said: []u8 = [];
	let overdue = false;
	for (true) {
		let left = poll::INDEF;
		match (deadline) {
		case void => void;
		case let at: time::instant =>
			left = time::diff(time::now(time::clock::MONOTONIC), at);
			if (left <= 0) left = poll::NONBLOCK;
		};
		let fds = [poll::pollfd { fd = read, events = poll::event::POLLIN, ... }];
		if (poll::poll(fds, left)? == 0) {
			overdue = true;
			exec::sig(child, signal::sig::KILL)?;
			break;
		};
		let chunk: [4096]u8 = [0...];
		match (io::read(read, chunk)?) {
		case let n: size => append(said, chunk[..n]...)!;
		case io::EOF => break;
		};
	};
	const status = exec::wait(&child)?;
	if (overdue) {
		free(said);
		return late;
	};
	io::seek(output, 0, io::whence::SET)?;
	return outcome {
		status = exec::exit(&status),
		output = io::drain(output)?,
		errors = said,
	};
};
