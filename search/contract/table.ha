use search::machine::{takes};

@init fn build() void = {
	const list: [_]promise = [
		listed("Imm", takes::IMM, A), listed("Wide", takes::WIDE, A), listed("Get", takes::FRAME, A),
		listed("Set", takes::FRAME, N), listed("Load", takes::ABS, A), listed("Store", takes::ABS, N),
		listed("Push", takes::NONE, N), listed("Pop", takes::NONE, AC), listed("Move", takes::NONE, C),
		listed("ReadWord", takes::NONE, A), listed("ReadByte", takes::NONE, A), listed("PutWord", takes::NONE, N),
		listed("PutByte", takes::NONE, N), listed("Invert", takes::NONE, A), listed("Negate", takes::NONE, A),
		promise { name = "JumpZero", takes = takes::JUMP, live = N, ruin = ruin::BEFORE_JUMP_ZERO },
		promise { name = "Jump", takes = takes::JUMP, live = A, ruin = ruin::BEFORE_JUMP },
		listed("Drop", takes::DROP, A),
		promise { name = "Leave", takes = takes::NONE, live = A, ruin = ruin::NEVER },
		listed("Add", takes::NONE, A), listed("Subtract", takes::NONE, A), listed("Multiply", takes::NONE, A),
		listed("Divide", takes::NONE, A), listed("Rest", takes::NONE, A), listed("Both", takes::NONE, A),
		listed("Either", takes::NONE, A), listed("Differ", takes::NONE, A), listed("ShiftLeft", takes::NONE, A),
		listed("ShiftRight", takes::NONE, A), listed("Same", takes::NONE, A), listed("Differs", takes::NONE, A),
		listed("Less", takes::NONE, A), listed("AtMost", takes::NONE, A), listed("More", takes::NONE, A),
		listed("AtLeast", takes::NONE, A), listed("FrameAddress", takes::FRAME, A), listed("GetAt", takes::OFF, A),
		listed("Plus", takes::OFF, A), listed("GetOther", takes::FRAME, AC), listed("PushOther", takes::NONE, A),
		listed("PushFrame", takes::FRAME, N), listed("PushAt", takes::OFF, A), listed("PopOther", takes::NONE, AC),
		listed("PopFrame", takes::FRAME, A), listed("PopAt", takes::OFF, A), listed("ByteAt", takes::OFF, A),
		listed("AddChecked", takes::JUMP, A), listed("SubtractChecked", takes::JUMP, A),
		listed("MultiplyChecked", takes::JUMP, A), listed("NegateChecked", takes::JUMP, A),
		listed("CompareFrame", takes::FRAME, AF), listed("JumpOutside", takes::JUMP, AC),
		listed("CompareAt", takes::OFF, ACF), listed("OtherAt", takes::OFF, AC),
		listed("ItemAddress", takes::NONE, A), listed("Scale", takes::OFF, AC), listed("Here", takes::NONE, A),
		listed("Reserve", takes::RESERVE, A), listed("Flip", takes::NONE, A), listed("PutThrough", takes::OFF, N),
		listed("PutByteThrough", takes::OFF, N), listed("PutAt", takes::OFF, N),
		listed("PutByteAt", takes::OFF, N), listed("PushAround", takes::NONE, N),
		listed("ClearFrame", takes::FRAME, A), listed("SetOther", takes::IMM, AC),
		listed("GetRegister", takes::REG, A), listed("SetRegister", takes::REG, N),
		listed("GetOtherRegister", takes::REG, AC), listed("SetRegisterOther", takes::REG, A),
		listed("PushRegister", takes::REG, N), listed("PopRegister", takes::REG, A),
		listed("CompareRegister", takes::REG, AF), listed("ClearRegister", takes::REG, A),
	];
	all = alloc(list...)!;
};
