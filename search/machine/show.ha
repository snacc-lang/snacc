// An instruction as a person reads it.
use fmt;
use io;

fn mnemonic(o: op) str = {
	switch (o) {
	case op::MOV, op::STORE, op::STOREB => return "mov";
	case op::LOADB => return "movzx";
	case op::LEA => return "lea";
	case op::IMUL => return "imul";
	case op::ADD => return "add";
	case op::OR => return "or";
	case op::AND => return "and";
	case op::SUB => return "sub";
	case op::XOR, op::ZERO => return "xor";
	case op::CMP => return "cmp";
	case op::PUSH => return "push";
	case op::POP, op::POPM => return "pop";
	case op::TEST => return "test";
	case op::NOT => return "not";
	case op::NEG => return "neg";
	case op::SHL => return "shl";
	case op::SHR => return "shr";
	case op::QUO => return "cqo; idiv rcx";
	case op::REM => return "cqo; idiv rcx; mov rax, rdx";
	case op::RET => return "leave; ret";
	case op::SET => return "set";
	case op::J => return "j";
	case op::JMP => return "jmp";
	case op::DROP => return "add rsp,";
	case op::RESERVE => return "sub rsp,";
	};
};

fn suffix(c: condition) str = {
	switch (c) {
	case condition::NONE => return "";
	case condition::E => return "e";
	case condition::NE => return "ne";
	case condition::L => return "l";
	case condition::GE => return "ge";
	case condition::LE => return "le";
	case condition::G => return "g";
	case condition::O => return "o";
	case condition::B => return "b";
	case condition::AE => return "ae";
	case condition::BE => return "be";
	case condition::A => return "a";
	};
};

fn full(r: reg) str = {
	switch (r) {
	case reg::A => return "rax";
	case reg::C => return "rcx";
	case reg::SP => return "rsp";
	case reg::NONE => return "";
	};
};

fn half(r: reg) str = if (r == reg::C) "ecx" else "eax";

fn source_name(o: operand) str = {
	switch (o) {
	case operand::A => return "rax";
	case operand::C => return "rcx";
	case operand::SP => return "rsp";
	case operand::IMM => return "v";
	case operand::NONE, operand::MEM => return "";
	};
};

fn place_name(out: io::handle, i: *ins) (void | io::error) = {
	switch (i.mem) {
	case addressing::FRAME => fmt::fprint(out, "[rbp+v]")?;
	case addressing::ABS => fmt::fprint(out, "[v]")?;
	case addressing::IND => fmt::fprintf(out, "[{}]", full(i.base))?;
	case addressing::SIB => fmt::fprint(out, "[rax+rcx]")?;
	case addressing::SIB8 => fmt::fprint(out, "[rcx+rax*8]")?;
	case addressing::DISP => fmt::fprintf(out, "[{}+v]", full(i.base))?;
	case addressing::REG => fmt::fprint(out, "R")?;
	case addressing::NONE => void;
	};
};

export fn show(out: io::handle, at: id) (void | io::error) = {
	const i = get(at);
	const name = mnemonic(i.op);
	if (i.op == op::QUO || i.op == op::REM || i.op == op::RET) {
		fmt::fprint(out, name)?;
		return;
	};
	if (i.op == op::SET) {
		fmt::fprintf(out, "set{} al; movzx eax, al", suffix(i.cc))?;
		return;
	};
	if (i.op == op::J || i.op == op::JMP) {
		fmt::fprintf(out, "{}{} v", name, suffix(i.cc))?;
		return;
	};
	fmt::fprintf(out, "{} ", name)?;
	if (i.mem != addressing::NONE) {
		switch (i.op) {
		case op::STORE, op::STOREB =>
			if (i.op == op::STOREB) fmt::fprint(out, "byte ")?;
			place_name(out, i)?;
			fmt::fprintf(out, ", {}", if (i.op == op::STORE) source_name(i.src) else if (i.src == operand::C) "cl" else "al")?;
		case op::LOADB =>
			fmt::fprintf(out, "{}, byte ", half(i.dst))?;
			place_name(out, i)?;
		case op::PUSH, op::POPM => place_name(out, i)?;
		case =>
			fmt::fprintf(out, "{}, ", full(i.dst))?;
			place_name(out, i)?;
		};
		return;
	};
	switch (i.op) {
	case op::ZERO => fmt::fprintf(out, "{0}, {0}", half(i.dst))?;
	case op::PUSH => fmt::fprint(out, source_name(i.src))?;
	case op::POP, op::NOT, op::NEG => fmt::fprint(out, full(i.dst))?;
	case op::TEST => fmt::fprintf(out, "{0}, {0}", source_name(i.src))?;
	case op::DROP, op::RESERVE => fmt::fprint(out, "v")?;
	case op::SHL, op::SHR =>
		fmt::fprintf(out, "{}, {}", full(i.dst), if (i.src == operand::C) "cl" else "v")?;
	case op::MOV =>
		if (i.src == operand::IMM) {
			if (i.tail == tail::EIGHT) {
				// The one that takes eight bytes goes by its own name.
				fmt::fprint(out, "rax, v (movabs)")?;
				return;
			};
			fmt::fprintf(out, "{}, v", half(i.dst))?;
		} else {
			fmt::fprintf(out, "{}, {}", full(i.dst), source_name(i.src))?;
		};
	case op::IMUL =>
		if (i.src == operand::IMM) {
			fmt::fprintf(out, "{0}, {0}, v", full(i.dst))?;
		} else {
			fmt::fprintf(out, "{}, {}", full(i.dst), source_name(i.src))?;
		};
	case => fmt::fprintf(out, "{}, {}", full(i.dst), source_name(i.src))?;
	};
};
