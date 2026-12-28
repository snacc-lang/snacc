@test fn a_line_has_to_be_there_exactly_once() void = {
	assert(replaced("a b c", "b", "x") as str == "a x c");
	assert(replaced("a b c", "d", "x") is changed);
	assert(replaced("a b b", "b", "x") is changed);
};
