// The bound on recursion, so that no file can overflow the stack.
use reference::tree;
use unix;

// How deep things may stand inside each other: a bracket around a value counts twice.
export def DEPTH: size = 4000;

// What the whole bound takes, with room to spare, and the most one level of it takes.
def STACK: unix::limit = 64 << 20;
def LEVEL: unix::limit = 16 << 10;

def DEEPER: str = "this is nested too deeply to read";

// Raises the stack limit as far as it is needed and allowed, and gives the depth that fits in it.
fn deepest() size = {
	let limit = unix::getrlimit(unix::resource::STACK);
	if (limit.soft < STACK) {
		limit.soft = if (limit.hard < STACK) limit.hard else STACK;
		// Up to the hard limit, which every process may do.
		unix::setrlimit(unix::resource::STACK, &limit)!;
	};
	const fits = limit.soft / LEVEL;
	return if (fits < DEPTH: unix::limit) fits: size else DEPTH;
};

// Every way the grammar leads back into itself passes through here.
fn enter(p: *parser) (void | tree::refused) = {
	if (p.depth >= p.deepest) {
		return refuse(p, tree::code::MEMORY, DEEPER);
	};
	p.depth += 1;
};

fn leave(p: *parser) void = p.depth -= 1;
