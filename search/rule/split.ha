use search::machine;

// Cuts a sequence into instructions of the compiler's own list, or void if it takes more than two.
export fn split(code: []bound, kinds: []kind, live: machine::places) ([]part | void) = {
	let ends: []size = [];
	defer free(ends);
	for (let i = 0z; i < len(code); i += 1) {
		if (machine::get(code[i].id).tail != machine::tail::NOTHING || i + 1 == len(code)) {
			append(ends, i + 1)!;
		};
	};
	if (len(ends) > 2) return;
	let parts: []part = [];
	let start = 0z;
	for (let end .. ends) {
		let after = live;
		for (let i = len(code); i > end; i -= 1) {
			const ins = machine::get(code[i - 1].id);
			after = after & ~ins.writes | ins.reads;
		};
		const slot = code[end - 1].slot;
		let k = kind {
			// What a value is follows from the instruction that brought it.
			takes = if (slot < 0) machine::takes::NONE else kinds[slot: size].takes,
			live = after,
			...
		};
		for (let i = start; i < end; i += 1) append(k.code, code[i].id)!;
		append(parts, part { kind = k, pick = if (slot < 0) 0u8 else slot: u8 })!;
		start = end;
	};
	return parts;
};
