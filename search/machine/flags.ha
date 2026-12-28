use search::word;

fn not(d: *word::domain, a: u64) u64 = word::apply(d, word::prim::INVERT, a);

// Whether the condition holds, or void when the model left the flags unknown.
export fn holds(d: *word::domain, cc: condition, s: *state) (u64 | void) = {
	if (cc == condition::O) {
		if (!s.sum) return;
		return s.overflowed;
	};
	if (!s.compared) return;
	const a = s.left, b = s.right;
	switch (cc) {
	case condition::E => return word::apply(d, word::prim::EQ, a, b);
	case condition::NE => return not(d, word::apply(d, word::prim::EQ, a, b));
	case condition::L => return word::apply(d, word::prim::SLT, a, b);
	case condition::GE => return not(d, word::apply(d, word::prim::SLT, a, b));
	case condition::G => return word::apply(d, word::prim::SLT, b, a);
	case condition::LE => return not(d, word::apply(d, word::prim::SLT, b, a));
	case condition::B => return word::apply(d, word::prim::ULT, a, b);
	case condition::AE => return not(d, word::apply(d, word::prim::ULT, a, b));
	case condition::A => return word::apply(d, word::prim::ULT, b, a);
	case condition::BE => return not(d, word::apply(d, word::prim::ULT, b, a));
	case condition::O, condition::NONE => abort("not a condition of a comparison");
	};
};

// Whether a signed sum or difference does not fit: both operands say one sign and the result the other.
fn overflows(d: *word::domain, by: word::prim, a: u64, b: u64, r: u64) u64 = {
	const x = word::apply(d, word::prim::XOR, a, b);
	let toward = word::apply(d, word::prim::XOR, a, r);
	switch (by) {
	case word::prim::ADD =>
		const agree = word::apply(d, word::prim::NOT, x);
		toward = word::apply(d, word::prim::AND, agree, toward);
	case word::prim::SUB =>
		toward = word::apply(d, word::prim::AND, x, toward);
	case => abort("not a sum");
	};
	return word::apply(d, word::prim::SLT, toward, word::lit(d, 0));
};
