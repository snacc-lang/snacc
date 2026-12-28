use search::machine::{takes};

@init fn build() void = {
	const list: [_]promise = [
		listed("imm", takes::IMM, A), listed("wide", takes::WIDE, A), listed("get", takes::FRAME, A),
		listed("set", takes::FRAME, N), listed("load", takes::ABS, A), listed("store", takes::ABS, N),
		listed("push", takes::NONE, N), listed("pop", takes::NONE, AC), listed("move", takes::NONE, C),
		listed("word", takes::NONE, A), listed("byte", takes::NONE, A), listed("put_word", takes::NONE, N),
		listed("put_byte", takes::NONE, N), listed("invert", takes::NONE, A), listed("negate", takes::NONE, A),
		promise { name = "jump_zero", takes = takes::JUMP, live = N, ruin = ruin::BEFORE_JUMP_ZERO },
		promise { name = "jump", takes = takes::JUMP, live = A, ruin = ruin::BEFORE_JUMP },
		listed("drop", takes::DROP, A),
		promise { name = "leave", takes = takes::NONE, live = A, ruin = ruin::NEVER },
		listed("add", takes::NONE, A), listed("subtract", takes::NONE, A), listed("multiply", takes::NONE, A),
		listed("divide", takes::NONE, A), listed("rest", takes::NONE, A), listed("both", takes::NONE, A),
		listed("either", takes::NONE, A), listed("differ", takes::NONE, A), listed("shift_left", takes::NONE, A),
		listed("shift_right", takes::NONE, A), listed("equal", takes::NONE, A), listed("differs", takes::NONE, A),
		listed("less", takes::NONE, A), listed("at_most", takes::NONE, A), listed("more", takes::NONE, A),
		listed("at_least", takes::NONE, A), listed("frame_address", takes::FRAME, A), listed("get_at", takes::OFF, A),
		listed("plus", takes::OFF, A), listed("get_other", takes::FRAME, AC), listed("push_other", takes::NONE, A),
		listed("push_frame", takes::FRAME, N), listed("push_at", takes::OFF, A), listed("pop_other", takes::NONE, AC),
		listed("pop_frame", takes::FRAME, A), listed("pop_at", takes::OFF, A), listed("byte_at", takes::OFF, A),
		listed("add_checked", takes::JUMP, A), listed("subtract_checked", takes::JUMP, A),
		listed("multiply_checked", takes::JUMP, A), listed("negate_checked", takes::JUMP, A),
		listed("compare_frame", takes::FRAME, AF), listed("jump_outside", takes::JUMP, AC),
		listed("compare_at", takes::OFF, ACF), listed("other_at", takes::OFF, AC),
		listed("item_address", takes::NONE, A), listed("scale", takes::OFF, AC), listed("here", takes::NONE, A),
		listed("reserve", takes::RESERVE, A), listed("flip", takes::NONE, A), listed("put_through", takes::OFF, N),
		listed("put_byte_through", takes::OFF, N), listed("put_at", takes::OFF, N),
		listed("put_byte_at", takes::OFF, N), listed("push_around", takes::NONE, N),
		listed("clear_frame", takes::FRAME, A), listed("set_other", takes::IMM, AC),
		listed("get_register", takes::REG, A), listed("set_register", takes::REG, N),
		listed("get_other_register", takes::REG, AC), listed("set_register_other", takes::REG, A),
		listed("push_register", takes::REG, N), listed("pop_register", takes::REG, A),
		listed("compare_register", takes::REG, AF), listed("clear_register", takes::REG, A),
	];
	all = alloc(list...)!;
};
