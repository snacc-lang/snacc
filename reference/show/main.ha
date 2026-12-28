// show FILE...: the tree reading gives, one node a line under its depth, or why the file is refused.
use fmt;
use fs;
use io;
use os;
use reference::lex;
use reference::parse;
use reference::tree;
use unix;

// A tree is as deep as its longest chain of operators, which has no bound, and writing it recurses.
def STACK: unix::limit = 1 << 27;

export fn main() void = {
	let limit = unix::getrlimit(unix::resource::STACK);
	if (limit.soft < STACK) {
		limit.soft = if (limit.hard < STACK) limit.hard else STACK;
		unix::setrlimit(unix::resource::STACK, &limit)!;
	};

	const paths = os::args[1..];
	if (len(paths) == 0) {
		fmt::fatal("usage: show FILE...");
	};
	let refusals = 0z;
	for (let path .. paths) {
		if (len(paths) > 1) {
			fmt::printfln("== {}", path)!;
		};
		match (read(path)) {
		case let source: []u8 =>
			match (parse::parse(lex::newlines(source))) {
			case let n: *tree::node =>
				write(n);
			case let r: tree::refused =>
				refusals += 1;
				const said = tree::words(r);
				fmt::printfln("refused {}", said)!;
				free(said);
			};
			free(source);
		case let e: io::error =>
			fmt::fatalf("{}: {}", path, io::strerror(e));
		case let e: fs::error =>
			fmt::fatalf("{}: {}", path, fs::strerror(e));
		};
	};
	flush();
	// One file answers by its exit code as well; many answer in what is written.
	os::exit(if (len(paths) == 1 && refusals > 0) 1 else 0);
};

fn read(path: str) ([]u8 | fs::error | io::error) = {
	const file = os::open(path)?;
	defer io::close(file)!;
	return io::drain(file)?;
};
