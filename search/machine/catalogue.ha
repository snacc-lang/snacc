// Every instruction there is: first those without a value, then for each kind of value those that end in one.
// An instruction is known by its number here, in every process of one search.

export type id = u16;

let all: []ins = [];
let without: []id = [];
let with: [10][]id = [[]...];

export fn get(i: id) *ins = &all[i];

export fn plain() []id = without;

export fn valued(t: takes) []id = with[t];

fn put(list: *[]id, i: ins) void = {
	append(list, len(all): id)!;
	append(all, i)!;
};

const regs: [2]reg = [reg::A, reg::C];
const conditions: [6]condition = [condition::E, condition::NE, condition::L, condition::GE, condition::LE, condition::G];
const jumps: [11]condition = [
	condition::E, condition::NE, condition::L, condition::GE, condition::LE,
	condition::G, condition::O, condition::B, condition::AE, condition::BE,
	condition::A,
];
type binary = struct { op: op, number: u8 };
const alu: [6]binary = [
	binary { op = op::ADD, number = 0 },
	binary { op = op::OR, number = 1 },
	binary { op = op::AND, number = 4 },
	binary { op = op::SUB, number = 5 },
	binary { op = op::XOR, number = 6 },
	binary { op = op::CMP, number = 7 },
];

fn number(r: reg) u8 = if (r == reg::C) 1 else 0;

fn whole(r: reg) operand = if (r == reg::C) operand::C else operand::A;

export fn x86(c: condition) u8 = {
	switch (c) {
	case condition::O => return 0;
	case condition::B => return 2;
	case condition::AE => return 3;
	case condition::E => return 4;
	case condition::NE => return 5;
	case condition::BE => return 6;
	case condition::A => return 7;
	case condition::L => return 12;
	case condition::GE => return 13;
	case condition::LE => return 14;
	case condition::G => return 15;
	case condition::NONE => abort("not a condition");
	};
};

// The bytes of one instruction: a front, then what names the register and the memory.
type buffer = struct { code: [8]u8, length: u8 };

fn join(front: []u8, more: u8...) buffer = {
	let b = buffer { ... };
	b.code[..len(front)] = front;
	b.code[len(front)..len(front) + len(more)] = more;
	b.length = (len(front) + len(more)): u8;
	return b;
};

fn view(b: *buffer) []u8 = b.code[..b.length];

fn modrm(front: []u8, field: u8, mem: addressing, base: reg) buffer = {
	const r = field << 3;
	switch (mem) {
	case addressing::FRAME => return join(front, 0x85 | r);
	case addressing::ABS => return join(front, 4 | r, 0x25);
	case addressing::IND => return join(front, number(base) | r);
	case addressing::SIB => return join(front, 4 | r, 8);
	case addressing::SIB8 => return join(front, 4 | r, 0xC1);
	case addressing::DISP => return join(front, 0x80 | number(base) | r);
	case addressing::NONE, addressing::REG => abort("not an address");
	};
};

// Every instruction with this memory operand.
fn touching(list: *[]id, mem: addressing, base: reg, tail: tail) void = {
	for (let r .. regs) {
		const n = number(r);
		const to = shape { dst = r, src = operand::MEM, mem = mem, base = base, tail = tail, ... };
		const from = shape { src = whole(r), mem = mem, base = base, tail = tail, ... };
		let b = modrm([0x48, 0x8B], n, mem, base);
		put(list, make(op::MOV, view(&b), to));
		b = modrm([0x48, 0x89], n, mem, base);
		put(list, make(op::STORE, view(&b), from));
		b = modrm([0x48, 0x0F, 0xAF], n, mem, base);
		put(list, make(op::IMUL, view(&b), to));
		for (let a .. alu) {
			b = modrm([0x48, a.number * 8 + 3], n, mem, base);
			put(list, make(a.op, view(&b), to));
		};
		const only = shape { dst = r, mem = mem, base = base, tail = tail, ... };
		if (mem != addressing::FRAME) {
			b = modrm([0x0F, 0xB6], n, mem, base);
			put(list, make(op::LOADB, view(&b), only));
			b = modrm([0x88], n, mem, base);
			put(list, make(op::STOREB, view(&b), from));
		};
		if (mem != addressing::IND && mem != addressing::ABS) {
			b = modrm([0x48, 0x8D], n, mem, base);
			put(list, make(op::LEA, view(&b), only));
		};
	};
	let b = modrm([0xFF], 6, mem, base);
	put(list, make(op::PUSH, view(&b), shape { src = operand::MEM, mem = mem, base = base, tail = tail, ... }));
	b = modrm([0x8F], 0, mem, base);
	put(list, make(op::POPM, view(&b), shape { mem = mem, base = base, tail = tail, ... }));
};

// Every instruction with a register that lasts over calls.
fn lasting(list: *[]id) void = {
	for (let r .. regs) {
		const n = number(r);
		const m = 0xC0 | n << 3;
		const to = shape { dst = r, src = operand::MEM, mem = addressing::REG, tail = tail::THIRD, ... };
		put(list, make(op::MOV, [0x48, 0x8B, m], to));
		put(list, make(op::STORE, [0x48, 0x89, m], shape { src = whole(r), mem = addressing::REG, tail = tail::THIRD, ... }));
		put(list, make(op::IMUL, [0x48, 0x0F, 0xAF, m], shape { dst = r, src = operand::MEM, mem = addressing::REG, tail = tail::FOURTH, ... }));
		for (let a .. alu) {
			put(list, make(a.op, [0x48, a.number * 8 + 3, m], to));
		};
	};
	put(list, make(op::PUSH, [0x40, 0x50], shape { src = operand::MEM, mem = addressing::REG, tail = tail::SECOND, ... }));
	put(list, make(op::POPM, [0x40, 0x58], shape { mem = addressing::REG, tail = tail::SECOND, ... }));
};
