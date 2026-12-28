// The order matters: the search tries instructions in it, and the first of equals wins.

fn values(list: *[]id, t: takes) void = {
	switch (t) {
	case takes::JUMP =>
		put(list, make(op::JMP, [0xE9], shape { tail = tail::JUMP, ... }));
		for (let c .. jumps) {
			put(list, make(op::J, [0x0F, 0x80 | x86(c)], shape { cc = c, tail = tail::JUMP, ... }));
		};
	case takes::REG => lasting(list);
	case takes::FRAME => touching(list, addressing::FRAME, reg::NONE, tail::OFFSET);
	case takes::ABS => touching(list, addressing::ABS, reg::NONE, tail::FOUR);
	case takes::DROP =>
		put(list, make(op::DROP, [0x48, 0x81, 0xC4], shape { tail = tail::AMOUNT, ... }));
	case takes::RESERVE =>
		put(list, make(op::RESERVE, [0x48, 0x81, 0xEC], shape { tail = tail::AMOUNT, ... }));
	case takes::WIDE =>
		put(list, make(op::MOV, [0x48, 0xB8], shape { dst = reg::A, src = operand::IMM, tail = tail::EIGHT, ... }));
	case takes::IMM, takes::OFF =>
		if (t == takes::IMM) touching(list, addressing::ABS, reg::NONE, tail::FOUR);
		put(list, make(op::PUSH, [0x68], shape { src = operand::IMM, tail = tail::PUSHED, ... }));
		for (let r .. regs) {
			const n = number(r);
			touching(list, addressing::DISP, r, tail::OFFSET);
			const k = shape { dst = r, src = operand::IMM, tail = tail::AMOUNT, ... };
			let four = k, one = k;
			four.tail = tail::FOUR;
			one.tail = tail::ONE;
			put(list, make(op::MOV, [0xB8 | n], four));
			put(list, make(op::IMUL, [0x48, 0x69, 0xC0 | n * 9], k));
			put(list, make(op::SHL, [0x48, 0xC1, 0xE0 | n], one));
			put(list, make(op::SHR, [0x48, 0xC1, 0xE8 | n], one));
			for (let a .. alu) {
				put(list, make(a.op, [0x48, 0x81, 0xC0 | a.number << 3 | n], k));
			};
		};
	case takes::NONE => void;
	};
};

// Every instruction without a value.
fn bare(list: *[]id) void = {
	for (let r .. regs) {
		const n = number(r);
		const o = if (r == reg::A) reg::C else reg::A;
		const m = number(o);
		put(list, make(op::MOV, [0x48, 0x89, 0xC0 | m << 3 | n], shape { dst = r, src = whole(o), ... }));
		put(list, make(op::ZERO, [0x31, 0xC0 | n * 9], shape { dst = r, ... }));
		put(list, make(op::PUSH, [0x50 | n], shape { src = whole(r), ... }));
		put(list, make(op::POP, [0x58 | n], shape { dst = r, ... }));
		put(list, make(op::TEST, [0x48, 0x85, 0xC0 | n * 9], shape { src = whole(r), ... }));
		put(list, make(op::NOT, [0x48, 0xF7, 0xD0 | n], shape { dst = r, ... }));
		put(list, make(op::MOV, [0x48, 0x89, 0xE0 | n], shape { dst = r, src = operand::SP, ... }));
		put(list, make(op::NEG, [0x48, 0xF7, 0xD8 | n], shape { dst = r, ... }));
		put(list, make(op::IMUL, [0x48, 0x0F, 0xAF, 0xC0 | n << 3 | m], shape { dst = r, src = whole(o), ... }));
		for (let a .. alu) {
			put(list, make(a.op, [0x48, a.number * 8 + 1, 0xC0 | m << 3 | n], shape { dst = r, src = whole(o), ... }));
		};
		touching(list, addressing::IND, r, tail::NOTHING);
	};
	touching(list, addressing::SIB, reg::NONE, tail::NOTHING);
	touching(list, addressing::SIB8, reg::NONE, tail::NOTHING);
	put(list, make(op::SHL, [0x48, 0xD3, 0xE0], shape { dst = reg::A, src = operand::C, ... }));
	put(list, make(op::SHR, [0x48, 0xD3, 0xE8], shape { dst = reg::A, src = operand::C, ... }));
	put(list, make(op::QUO, [0x48, 0x99, 0x48, 0xF7, 0xF9], shape { count = 2, ... }));
	put(list, make(op::REM, [0x48, 0x99, 0x48, 0xF7, 0xF9, 0x48, 0x89, 0xD0], shape { count = 3, ... }));
	put(list, make(op::RET, [0xC9, 0xC3], shape { count = 2, ... }));
	for (let c .. conditions) {
		put(list, make(op::SET, [0x0F, 0x90 | x86(c), 0xC0, 0x0F, 0xB6, 0xC0], shape { dst = reg::A, cc = c, count = 2, ... }));
	};
};

@init fn build() void = {
	bare(&without);
	for (let t = takes::IMM; t <= takes::REG; t += 1) {
		values(&with[t], t);
	};
};

@fini fn drop() void = {
	free(all);
	free(without);
	for (let l .. with) {
		free(l);
	};
};
