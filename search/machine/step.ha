use search::word;
use search::word::{prim};

// Adds what one instruction does to the state. False when the model does not cover it.
// `slot` is which instruction of the window supplies the value, or -1.
export fn step(d: *word::domain, j: *journal, s: *state, i: *ins, slot: i8, values: []u64) bool = {
	let v = 0u64;
	if (slot >= 0) {
		v = values[slot: size];
		switch (i.tail) {
		case tail::ONE => v = word::apply(d, prim::SEXT8, v);
		case tail::FOUR, tail::OFFSET, tail::AMOUNT, tail::PUSHED =>
			v = word::apply(d, prim::SEXT32, v);
		case => void;
		};
	};
	let addr = 0u64;
	switch (i.mem) {
	case addressing::NONE => void;
	case addressing::FRAME => addr = word::apply(d, prim::ADD, s.bp, v);
	case addressing::REG =>
		const off = word::apply(d, prim::MUL, v, word::lit(d, 8));
		addr = word::apply(d, prim::ADD, word::lit(d, FILE), off);
	case addressing::ABS => addr = v;
	case addressing::IND => addr = read(s, i.base);
	case addressing::SIB => addr = word::apply(d, prim::ADD, s.a, s.c);
	case addressing::SIB8 =>
		const scaled = word::apply(d, prim::MUL, s.a, word::lit(d, 8));
		addr = word::apply(d, prim::ADD, s.c, scaled);
	case addressing::DISP => addr = word::apply(d, prim::ADD, read(s, i.base), v);
	};
	if (i.op == op::LEA) {
		write(s, i.dst, addr);
		return true;
	};
	if (j.recording && i.mem != addressing::NONE && i.mem != addressing::REG) {
		const under: (void | u64) = if (i.mem == addressing::FRAME) void else s.sp;
		append(j.accesses, access {
			at = addr,
			whole = i.op != op::LOADB && i.op != op::STOREB,
			under = under,
		})!;
	};
	switch (i.op) {
	case op::STORE =>
		s.memory = word::apply(d, prim::STORE, s.memory, addr, operand_value(s, i.src));
		return true;
	case op::STOREB =>
		put_byte(d, s, addr, operand_value(s, i.src));
		return true;
	case op::LOADB =>
		write(s, i.dst, byte(d, s.memory, addr));
		return true;
	case op::POPM =>
		const x = pop(d, s);
		s.memory = word::apply(d, prim::STORE, s.memory, addr, x);
		return true;
	case => void;
	};
	let x = 0u64;
	switch (i.src) {
	case operand::MEM => x = word::apply(d, prim::LOAD, s.memory, addr);
	case operand::IMM => x = v;
	case operand::A => x = s.a;
	case operand::C => x = s.c;
	case operand::SP => x = s.sp;
	case operand::NONE => void;
	};
	switch (i.op) {
	case op::MOV =>
		if (i.src == operand::IMM && i.tail != tail::EIGHT) x = word::apply(d, prim::ZEXT32, x);
		write(s, i.dst, x);
	case op::ZERO =>
		write(s, i.dst, word::apply(d, prim::SUB, s.a, s.a));
		forget(s);
	case op::PUSH =>
		s.sp = word::apply(d, prim::SUB, s.sp, word::lit(d, 8));
		s.memory = word::apply(d, prim::STORE, s.memory, s.sp, x);
	case op::POP =>
		write(s, i.dst, pop(d, s));
	case op::DROP =>
		s.sp = word::apply(d, prim::ADD, s.sp, v);
		forget(s);
	case op::RESERVE =>
		s.sp = word::apply(d, prim::SUB, s.sp, v);
		forget(s);
	case op::TEST =>
		compare(s, x, word::apply(d, prim::SUB, x, x));
		s.sum = false;
	case op::SET =>
		if (!s.compared) return false;
		match (holds(d, i.cc, s)) {
		case void => return false;
		case let t: u64 =>
			s.a = word::apply(d, prim::PICK, t, word::lit(d, 1), word::lit(d, 0));
		};
	case op::J =>
		match (holds(d, i.cc, s)) {
		case void => return false;
		case let t: u64 => jump(s, flow::BRANCH, t, slot);
		};
	case op::JMP => jump(s, flow::JUMP, word::always(d), slot);
	case op::RET => jump(s, flow::RET, 0, -1);
	case op::QUO, op::REM =>
		append(j.divisions, division { older = s.divisions, a = s.a, c = s.c })!;
		s.divisions = len(j.divisions): u32;
		s.divided += 1;
		const by = if (i.op == op::QUO) prim::QUO else prim::REM;
		s.a = word::apply(d, by, s.a, s.c);
		forget(s);
	case op::NEG =>
		const y = read(s, i.dst);
		const zero = word::apply(d, prim::SUB, y, y);
		const r = word::apply(d, prim::SUB, zero, y);
		write(s, i.dst, r);
		s.compared = false;
		know(s, overflows(d, prim::SUB, zero, y, r));
	case op::NOT =>
		write(s, i.dst, word::apply(d, prim::NOT, read(s, i.dst)));
	case op::SHL =>
		write(s, i.dst, word::apply(d, prim::SHL, read(s, i.dst), x));
		forget(s);
	case op::SHR =>
		write(s, i.dst, word::apply(d, prim::LSHR, read(s, i.dst), x));
		forget(s);
	case op::CMP =>
		const y = read(s, i.dst);
		compare(s, y, x);
		const r = word::apply(d, prim::SUB, y, x);
		know(s, overflows(d, prim::SUB, y, x, r));
	case op::IMUL =>
		const y = read(s, i.dst);
		write(s, i.dst, word::apply(d, prim::MUL, y, x));
		s.compared = false;
		know(s, word::apply(d, prim::MULO, y, x));
	case op::ADD =>
		const y = read(s, i.dst);
		const r = word::apply(d, prim::ADD, y, x);
		write(s, i.dst, r);
		s.compared = false;
		know(s, overflows(d, prim::ADD, y, x, r));
	case op::SUB =>
		const y = read(s, i.dst);
		const r = word::apply(d, prim::SUB, y, x);
		write(s, i.dst, r);
		compare(s, y, x);
		know(s, overflows(d, prim::SUB, y, x, r));
	case op::AND, op::OR, op::XOR =>
		const by = switch (i.op) {
		case op::AND => yield prim::AND;
		case op::OR => yield prim::OR;
		case => yield prim::XOR;
		};
		const r = word::apply(d, by, read(s, i.dst), x);
		write(s, i.dst, r);
		compare(s, r, word::apply(d, prim::SUB, r, r));
		s.sum = false;
	case op::STORE, op::STOREB, op::LOADB, op::LEA, op::POPM =>
		abort("done above");
	};
	return true;
};

fn operand_value(s: *state, o: operand) u64 = {
	switch (o) {
	case operand::A => return s.a;
	case operand::C => return s.c;
	case operand::SP => return s.sp;
	case operand::NONE, operand::IMM, operand::MEM => abort("not a register");
	};
};

fn compare(s: *state, left: u64, right: u64) void = {
	s.compared = true;
	s.left = left;
	s.right = right;
};

fn know(s: *state, overflowed: u64) void = {
	s.sum = true;
	s.overflowed = overflowed;
};

fn forget(s: *state) void = {
	s.compared = false;
	s.sum = false;
};

fn jump(s: *state, ctl: flow, taken: u64, slot: i8) void = {
	s.ctl = ctl;
	s.taken = taken;
	s.slot = slot;
};

fn pop(d: *word::domain, s: *state) u64 = {
	const x = word::apply(d, prim::LOAD, s.memory, s.sp);
	s.sp = word::apply(d, prim::ADD, s.sp, word::lit(d, 8));
	return x;
};

// The word a byte is in, and how far up it stands there.
fn within(d: *word::domain, addr: u64) (u64, u64) = {
	const at = word::apply(d, prim::AND, addr, word::lit(d, ~7u64));
	const low = word::apply(d, prim::AND, addr, word::lit(d, 7));
	return (at, word::apply(d, prim::SHL, low, word::lit(d, 3)));
};

fn byte(d: *word::domain, memory: u64, addr: u64) u64 = {
	const (at, up) = within(d, addr);
	const whole = word::apply(d, prim::LOAD, memory, at);
	const down = word::apply(d, prim::LSHR, whole, up);
	return word::apply(d, prim::AND, down, word::lit(d, 255));
};

fn put_byte(d: *word::domain, s: *state, addr: u64, v: u64) void = {
	const (at, up) = within(d, addr);
	const whole = word::apply(d, prim::LOAD, s.memory, at);
	const mask = word::apply(d, prim::SHL, word::lit(d, 255), up);
	const kept = word::apply(d, prim::AND, whole, word::apply(d, prim::NOT, mask));
	const low = word::apply(d, prim::AND, v, word::lit(d, 255));
	const put = word::apply(d, prim::SHL, low, up);
	s.memory = word::apply(d, prim::STORE, s.memory, at, word::apply(d, prim::OR, kept, put));
};
