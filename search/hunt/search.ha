// Breadth first over sequences of up to three instructions, keeping one way to every state.
use search::index;
use search::machine;
use search::rule;
use search::word;
use sort;

type window = struct {
	kinds: []rule::kind,
	guards: []rule::guard,
	old: []rule::bound,
	live: machine::places,
	budget: rule::cost,
	most: rule::cost,
};

// A sequence, and the first trial after it.
type node = struct {
	state: machine::state,
	code: [3]rule::bound,
	length: u8,
	spent: rule::cost,
	slots: u8, // how many of its instructions take a value
};

type found = struct { total: u32, order: size, code: [3]rule::bound, length: u8, spent: rule::cost };

type option = struct { at: rule::bound, ins: *machine::ins, does: rule::wants };

// Where the journals stood, to forget what a candidate that is dropped wrote.
type point = struct { writes: size, divisions: size };

fn note(h: *hunter) point = point { writes = len(h.values.writes), divisions = len(h.journal.divisions) };

fn rewind(h: *hunter, m: point) void = {
	h.values.writes = h.values.writes[..m.writes];
	h.journal.divisions = h.journal.divisions[..m.divisions];
};

// The instructions worth trying for this window.
fn pool(w: *window) []option = {
	let ops: [32]bool = [false...];
	for (let b .. w.old) ops[machine::get(b.id).op: size] = true;
	const always: [_]machine::op = [
		machine::op::MOV, machine::op::ZERO, machine::op::TEST, machine::op::CMP,
		machine::op::PUSH, machine::op::POP, machine::op::POPM, machine::op::LEA,
		machine::op::STORE,
	];
	for (let o .. always) ops[o: size] = true;
	if (ops[machine::op::SET: size]) ops[machine::op::J: size] = true;
	let out: []option = [];
	for (let id .. machine::plain()) {
		offer(&out, &ops, id, -1);
	};
	for (let n = 0z; n < len(w.kinds); n += 1) {
		if (w.kinds[n].takes == machine::takes::NONE || w.guards[n] != rule::guard::ANY) continue;
		for (let id .. machine::valued(w.kinds[n].takes)) {
			offer(&out, &ops, id, n: i8);
		};
	};
	return out;
};

fn offer(out: *[]option, ops: *[32]bool, id: machine::id, slot: i8) void = {
	const ins = machine::get(id);
	if (!ops[ins.op: size]) return;
	append(out, option { at = rule::bound { id = id, slot = slot }, ins = ins, does = rule::effects(ins) })!;
};

fn has_op(code: []rule::bound, op: machine::op) bool = {
	for (let b .. code) {
		if (machine::get(b.id).op == op) return true;
	};
	return false;
};

// The state after the code from the start of a trial, or false.
fn after(h: *hunter, t: *trial, code: []rule::bound, s: *machine::state) bool = {
	*s = t.start;
	return rule::run(&h.values, &h.journal, s, code, t.values);
};

// Whether the code does on the other trials what the window does.
fn agrees(h: *hunter, ts: []trial, goals: []machine::state, code: []rule::bound, live: machine::places) bool = {
	for (let i = 1z; i < len(ts); i += 1) {
		const before = note(h);
		let s = ts[i].start;
		const ok = after(h, &ts[i], code, &s)
			&& rule::same(&h.values, &h.journal, &s, &goals[i], live);
		rewind(h, before);
		if (!ok) return false;
	};
	return true;
};

fn cheaper(a: const *opaque, b: const *opaque) int = {
	const a = a: const *found, b = b: const *found;
	if (a.total != b.total) return if (a.total < b.total) -1 else 1;
	return if (a.order < b.order) -1 else if (a.order > b.order) 1 else 0;
};

// Adds the finds for these guards and gives what the best of them costs.
fn guarded(h: *hunter, w: *window, finds: *[]rule::find) (rule::cost | void) = {
	word::reset(&h.values);
	h.journal.divisions = h.journal.divisions[..0];
	let ts = trials(w.kinds, w.guards);
	let goals: [TRIALS]machine::state = [ts[0].start...];
	for (let i = 0z; i < TRIALS; i += 1) {
		if (!after(h, &ts[i], w.old, &goals[i])) return;
	};
	const options = pool(w);
	defer free(options);
	const flags = w.live & machine::places::F != 0 || has_op(w.old, machine::op::SET)
		|| has_op(w.old, machine::op::J);
	let all = candidates(h, w, &ts, &goals, options, flags);
	defer free(all);
	sort::sort(all, size(found), &cheaper)!;

	let best: (rule::cost | void) = void;
	let kept = 0;
	for (let i = 0z; i < len(all) && i < 12 && kept < 2; i += 1) {
		const code = all[i].code[..all[i].length];
		const parts = match (rule::split(code, w.kinds, w.live)) {
		case void => continue;
		case let p: []rule::part => yield p;
		};
		if (!rule::prove(&h.prover, &h.question, w.kinds, w.guards, w.old, code, w.live)) {
			for (let p .. parts) rule::finish(p.kind);
			free(parts);
			continue;
		};
		append(finds, rule::find {
			guards = alloc(w.guards...)!,
			parts = parts,
			saved = rule::minus(w.budget, all[i].spent),
		})!;
		if (best is void) best = all[i].spent;
		kept += 1;
	};
	return best;
};

fn candidates(
	h: *hunter,
	w: *window,
	ts: *[TRIALS]trial,
	goals: *[TRIALS]machine::state,
	options: []option,
	flags: bool,
) []found = {
	let out: []found = [];
	let level: []node = [];
	let next: []node = [];
	defer free(level);
	defer free(next);
	append(level, node { state = ts[0].start, ... })!;
	if (matches_at_once(h, w, ts, goals)) append(out, found { ... })!;

	// Per state ever kept: the cheapest sum, and where it stands in the level being built.
	let costs: []u32 = [];
	let places: []size = [];
	let levels: []u8 = [];
	defer free(costs);
	defer free(places);
	defer free(levels);
	index::clear(&h.seen);
	let key: []u64 = [];
	let scratch: []u64 = [];
	defer free(key);
	defer free(scratch);

	for (let left = 2; left >= 0; left -= 1) {
		next = next[..0];
		for (let at &.. level) {
			const (lacks, words) = rule::lacking(&h.values, &at.state, &goals[0], w.live, &scratch);
			if (words > left: size + 1) continue;
			for (let o &.. options) {
				// The last instruction has to put right everything that is left.
				if (left == 0 && lacks & ~o.does != 0) continue;
				const now = rule::plus(at.spent, rule::of(o.ins));
				if (!rule::within(now, w.most) || rule::equal(now, w.most)) continue;
				const before = note(h);
				let s = at.state;
				if (!machine::step(&h.values, &h.journal, &s, o.ins, o.at.slot, ts[0].values)) {
					rewind(h, before);
					continue;
				};
				let code = at.code;
				code[at.length] = o.at;
				const length = at.length + 1;
				if (rule::same(&h.values, &h.journal, &s, &goals[0], w.live)
						&& agrees(h, ts, goals, code[..length], w.live)) {
					append(out, found {
						total = rule::sum(now),
						order = len(out),
						code = code,
						length = length,
						spent = now,
					})!;
					rewind(h, before);
					continue;
				};
				const slots = at.slots + (if (o.ins.tail != machine::tail::NOTHING) 1u8 else 0u8);
				if (left == 0 || s.ctl != machine::flow::ON || slots == 2) {
					rewind(h, before);
					continue;
				};
				rule::key(&h.values, &h.journal, &s, flags, slots, &key);
				const (member, new) = index::add(&h.seen, key);
				if (new) {
					append(costs, ~0u32)!;
					append(places, 0)!;
					append(levels, 0)!;
				};
				if (rule::sum(now) >= costs[member]) {
					rewind(h, before);
					continue;
				};
				costs[member] = rule::sum(now);
				const kept = node { state = s, code = code, length = length, spent = now, slots = slots };
				if (levels[member] == left: u8 + 1) {
					next[places[member]] = kept;
				} else {
					levels[member] = left: u8 + 1;
					places[member] = len(next);
					append(next, kept)!;
				};
			};
		};
		const spent = level;
		level = next;
		next = spent;
	};
	return out;
};

fn matches_at_once(
	h: *hunter,
	w: *window,
	ts: *[TRIALS]trial,
	goals: *[TRIALS]machine::state,
) bool = {
	for (let i = 0z; i < TRIALS; i += 1) {
		let s = ts[i].start;
		if (!rule::same(&h.values, &h.journal, &s, &goals[i], w.live)) return false;
	};
	return true;
};
