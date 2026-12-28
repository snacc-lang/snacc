// Jobs spread over forked processes. A job is its number, since the workers see everything the parent saw
// when they started; what it gives comes back as words through a pipe.
use bufio;
use errors;
use fmt;
use io;
use os;
use os::exec;
use unix::poll;
use unix::signal;

export type failed = !(exec::error | io::error | errors::error | poll::error | nomem);

// A worker ended before it answered, on the job of this number.
export type lost = !size;

export fn say(e: failed) str = {
	match (e) {
	case let e: exec::error => return exec::strerror(e);
	case let e: io::error => return io::strerror(e);
	case let e: poll::error => return poll::strerror(e);
	case let e: errors::error => return errors::strerror(e);
	case nomem => return "out of memory";
	};
};

export type work = struct {
	context: *opaque,
	// What a worker keeps between its jobs.
	start: *fn(context: *opaque) *opaque,
	run: *fn(context: *opaque, worker: *opaque, job: size, out: *[]u64) void,
	stop: *fn(worker: *opaque) void,
};

type worker = struct { process: exec::process, orders: io::file, results: io::file, busy: bool, job: size };

fn words(w: []u64) []u8 = (w: *[*]u64: *[*]u8)[..len(w) * size(u64)];

fn send(to: io::file, w: []u64) (void | io::error) = {
	io::writeall(to, words(w))?;
};

// False at the end of the pipe.
fn receive(from: io::file, w: []u64) (bool | io::error) = {
	match (io::readall(from, words(w))?) {
	case size => return true;
	case io::EOF => return false;
	};
};

fn serve(w: *work, orders: io::file, results: io::file) (void | failed) = {
	const state = w.start(w.context);
	defer w.stop(state);
	let out: []u64 = [];
	let job: [1]u64 = [0];
	for (receive(orders, job)?) {
		out = out[..0];
		append(out, [job[0], 0]...)!;
		w.run(w.context, state, job[0]: size, &out);
		out[1] = len(out): u64 - 2;
		send(results, out)?;
	};
};

fn hire(w: *work, others: []worker) (worker | failed) = {
	// A child that leaves writes out what it inherited in the buffer, a second time.
	bufio::flush(os::stdout)?;
	const (orders, give) = exec::pipe();
	const (take, results) = exec::pipe();
	match (exec::fork()?) {
	case let child: exec::process =>
		io::close(orders)?;
		io::close(results)?;
		return worker { process = child, orders = give, results = take, busy = false, job = 0 };
	case void =>
		// The ends that are the parent's, also those of the workers before, or no pipe ever ends.
		io::close(give): void;
		io::close(take): void;
		for (let o .. others) {
			io::close(o.orders): void;
			io::close(o.results): void;
		};
		match (serve(w, orders, results)) {
		case void => os::exit(0);
		case let e: failed => fmt::fatalf("search: a worker: {}", say(e));
		};
	};
};

fn dismiss(all: []worker, kill: bool) (void | failed) = {
	for (let w .. all) {
		if (kill) exec::sig(w.process, signal::sig::KILL)?;
		io::close(w.orders)?;
	};
	for (let w &.. all) {
		exec::wait(&w.process)?;
		io::close(w.results)?;
	};
};

fn order(w: *worker, next: *size, jobs: size) (void | failed) = {
	w.busy = *next < jobs;
	if (w.busy) {
		w.job = *next;
		send(w.orders, [*next: u64])?;
		*next += 1;
	};
};

// What each job gave, by its number.
export fn map(count: size, jobs: size, w: *work) ([][]u64 | lost | failed) = {
	signal::ignore(signal::sig::PIPE);
	let results: [][]u64 = [];
	for (let i = 0z; i < jobs; i += 1) append(results, [])!;
	let all: []worker = [];
	defer free(all);
	const wanted = if (count < jobs) count else jobs;
	for (let i = 0z; i < wanted; i += 1) {
		append(all, hire(w, all)?)!;
	};
	let next = 0z;
	for (let worker &.. all) order(worker, &next, jobs)?;
	let fds: []poll::pollfd = [];
	defer free(fds);
	for (let answered = 0z; answered < jobs) {
		fds = fds[..0];
		for (let worker .. all) {
			// A negative descriptor is passed over.
			const fd: io::file = if (worker.busy) worker.results else -1;
			append(fds, poll::pollfd { fd = fd, events = poll::event::POLLIN, ... })!;
		};
		poll::poll(fds)?;
		for (let i = 0z; i < len(all); i += 1) {
			if (fds[i].revents == 0) continue;
			let head: [2]u64 = [0...];
			if (!receive(all[i].results, head)?) {
				const job = all[i].job;
				dismiss(all, true)?;
				return job: lost;
			};
			let body: []u64 = [];
			for (let k = 0u64; k < head[1]; k += 1) append(body, 0)!;
			if (head[1] > 0 && !receive(all[i].results, body)?) {
				const job = all[i].job;
				dismiss(all, true)?;
				return job: lost;
			};
			results[head[0]: size] = body;
			answered += 1;
			order(&all[i], &next, jobs)?;
		};
	};
	dismiss(all, false)?;
	return results;
};
