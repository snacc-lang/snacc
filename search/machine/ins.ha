// The slice of x86-64 the search knows.

export type op = enum u8 {
	MOV, STORE, STOREB, LOADB, LEA, IMUL, ADD, OR, AND, SUB, XOR, CMP,
	PUSH, POP, POPM, ZERO, TEST, NOT, NEG, SHL, SHR, QUO, REM, RET, SET,
	J, JMP, DROP, RESERVE,
};
export type reg = enum u8 { NONE, A, C, SP };
// Where the second operand comes from.
export type operand = enum u8 { NONE, A, C, SP, IMM, MEM };
export type addressing = enum u8 { NONE, FRAME, ABS, IND, SIB, SIB8, DISP, REG };
export type condition = enum u8 { NONE, E, NE, L, GE, LE, G, O, B, AE, BE, A };
// What follows the bytes, numbered as in x86.sn.
export type tail = enum u8 {
	NOTHING = 0, FOUR = 1, EIGHT = 2, JUMP = 3, MARK = 4, ONE = 5,
	// A register in the last byte, and how far from the end its highest bit stands.
	SECOND = 8, THIRD = 9, FOURTH = 10,
	// Four bytes, or one when the encoder can.
	OFFSET = 11, AMOUNT = 12, PUSHED = 13,
};
// What the value of an instruction is.
export type takes = enum u8 { NONE, IMM, OFF, WIDE, FRAME, ABS, DROP, RESERVE, JUMP, REG };

// Registers and flags, as sets.
export type places = enum u8 { NONE = 0, A = 1, C = 2, F = 4 };

export type ins = struct {
	op: op,
	code: [8]u8,
	length: u8,
	dst: reg,
	src: operand,
	mem: addressing,
	base: reg,
	cc: condition,
	tail: tail,
	count: u8,
	touch: u8,
	reads: places,
	writes: places,
};

export fn width(t: tail) u8 = {
	switch (t) {
	case tail::NOTHING, tail::MARK, tail::SECOND, tail::THIRD, tail::FOURTH =>
		return 0;
	case tail::ONE, tail::OFFSET, tail::AMOUNT, tail::PUSHED =>
		return 1;
	case tail::FOUR, tail::JUMP =>
		return 4;
	case tail::EIGHT =>
		return 8;
	};
};

export fn bytes(i: *ins) []u8 = i.code[..i.length];

export fn size_of(i: *ins) u32 = i.length + width(i.tail): u32;

export fn place(r: reg) places = {
	switch (r) {
	case reg::A => return places::A;
	case reg::C => return places::C;
	case reg::NONE, reg::SP => return places::NONE;
	};
};

fn source(o: operand) places = {
	switch (o) {
	case operand::A => return places::A;
	case operand::C => return places::C;
	case operand::NONE, operand::SP, operand::IMM, operand::MEM => return places::NONE;
	};
};

// The parts of an instruction that are not the same for all.
type shape = struct {
	dst: reg,
	src: operand,
	mem: addressing,
	base: reg,
	cc: condition,
	tail: tail,
	count: u8,
};

// Fills in what the instruction reads, writes and how often it touches memory.
fn make(op: op, code: []u8, k: shape) ins = {
	let reads = source(k.src) | place(k.base);
	if (k.mem == addressing::SIB || k.mem == addressing::SIB8) reads |= places::A | places::C;
	if (k.dst != reg::NONE) {
		switch (op) {
		case op::MOV, op::ZERO, op::POP, op::LOADB, op::SET, op::LEA => void;
		case => reads |= place(k.dst);
		};
	};
	let writes = if (op == op::CMP) places::NONE else place(k.dst);
	switch (op) {
	case op::SET, op::J => reads |= places::F;
	case op::QUO, op::REM =>
		reads |= places::A | places::C;
		writes |= places::A;
	case op::RET => reads |= places::A;
	case => void;
	};
	switch (op) {
	case op::CMP, op::TEST, op::ZERO, op::DROP, op::RESERVE, op::QUO, op::REM,
		op::NEG, op::SHL, op::SHR, op::IMUL, op::ADD, op::OR, op::AND,
		op::SUB, op::XOR =>
		writes |= places::F;
	case => void;
	};
	let touch = 0u8;
	if (k.mem != addressing::NONE && k.mem != addressing::REG && op != op::LEA) touch += 1;
	if (op == op::PUSH || op == op::POP || op == op::POPM) touch += 1;
	let i = ins {
		op = op,
		length = len(code): u8,
		dst = k.dst,
		src = k.src,
		mem = k.mem,
		base = k.base,
		cc = k.cc,
		tail = k.tail,
		count = if (k.count == 0) 1 else k.count,
		touch = touch,
		reads = reads,
		writes = writes,
		...
	};
	i.code[..len(code)] = code;
	return i;
};
