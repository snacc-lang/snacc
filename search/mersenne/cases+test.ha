@test fn draws_what_python_draws() void = {
	let r = seeded(7);
	// random.Random(7): getrandbits(64), getrandbits(31), randint(0, 200), random() < 0.5
	const a = bits(&r, 64);
	const b = bits(&r, 31);
	const c = between(&r, 0, 200);
	const d = coin(&r);
	assert(a == 17485029721327973432u64 && b == 323946139 && c == 101 && d == false);
};
