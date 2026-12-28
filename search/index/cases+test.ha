@test fn a_set_numbers_its_members_in_order() void = {
	let x = index { ... };
	defer finish(&x);
	clear(&x);
	for (let i = 0u64; i < 3000; i += 1) {
		const (member, new) = add(&x, [i, i * i]);
		assert(member: u64 == i && new);
	};
	const (member, new) = add(&x, [7, 49]);
	assert(member == 7 && !new);
	clear(&x);
	assert(find(&x, [7u64, 49]) is void);
	const (member, new) = add(&x, [7, 49]);
	assert(member == 0 && new);
};
