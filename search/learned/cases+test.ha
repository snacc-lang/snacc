use search::rule;

fn found(bytes: u32) rule::find = {
	let f = rule::find { guards = alloc([rule::guard::ANY])!, ... };
	f.saved.bytes = bytes;
	return f;
};

@test fn of_two_finds_for_one_window_the_best_counts() void = {
	const old = table { first = 1, ... };
	const better = found(9), worse = found(2), other = found(1);
	const window: [1]u32 = [1], elsewhere: [1]u32 = [2];
	const offers = [
		offer { window = window, find = &better },
		offer { window = window, find = &worse },
		offer { window = elsewhere, find = &other },
	];
	const new = learn(&old, offers);
	defer release(new);
	assert(len(new.rules) == 2);
	// The best is tried first, and the last one is.
	assert(new.rules[0].window[0] == 2);
	assert(new.rules[1].saved.bytes == 9);
};
