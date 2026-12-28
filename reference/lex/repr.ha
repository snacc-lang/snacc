use fmt;
use sort;
use sort::cmp;

// The sentence for a character snacc has no use for, quoted as Python's `repr` does.
fn meaningless(r: rune) str = {
	const n = r: u32;
	const rest = "has no meaning in snacc";
	if (r == '\\') return fmt::asprintf("'\\\\' {}", rest)!;
	if (n >= 0x20 && n < 0x7f || n >= 0x80 && printable(n)) return fmt::asprintf("'{}' {}", r, rest)!;
	if (n < 0x100) return fmt::asprintf("'\\x{:.2x}' {}", n, rest)!;
	if (n < 0x10000) return fmt::asprintf("'\\u{:.4x}' {}", n, rest)!;
	return fmt::asprintf("'\\U{:.8x}' {}", n, rest)!;
};

fn printable(n: u32) bool = sort::search(hidden, size([2]u32), &n, &within) is void;

fn within(key: const *opaque, range: const *opaque) int = {
	const n = *(key: const *u32);
	const r = *(range: const *[2]u32);
	return if (n < r[0]) -1 else if (n > r[1]) 1 else 0;
};
