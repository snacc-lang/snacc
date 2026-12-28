// Finds cheaper equivalents for a window of instructions: tested on concrete states, then proven.
use search::index;
use search::machine;
use search::prover;
use search::rule;
use search::word;

// As long as a proof may take.
def MILLIS: u32 = 4000;

export type hunter = struct {
	prover: prover::prover,
	question: rule::question,
	values: word::domain,
	journal: machine::journal,
	seen: index::index,
};

export fn new() hunter = hunter {
	prover = prover::new(MILLIS),
	question = rule::empty(),
	values = word::domain { ... },
	journal = machine::journal { ... },
	seen = index::index { ... },
};

export fn finish(h: *hunter) void = {
	prover::finish(&h.prover);
	rule::release(&h.question);
	word::finish(&h.values);
	machine::finish(&h.journal);
	index::finish(&h.seen);
};

// Which values of a window a rule may ask something of.
fn choices(kinds: []rule::kind, n: size) []rule::guard = {
	let out: []rule::guard = [];
	append(out, rule::guard::ANY)!;
	const takes = kinds[n].takes;
	if (takes == machine::takes::IMM || takes == machine::takes::OFF) append(out, rule::guard::ZERO)!;
	if (n > 0 && (takes == machine::takes::FRAME || takes == machine::takes::ABS || takes == machine::takes::REG)
			&& kinds[n - 1].takes == takes) {
		append(out, rule::guard::SAME)!;
	};
	return out;
};

// Every choice of guards, the last value turning fastest, with at most one that asks for something.
fn guardings(kinds: []rule::kind) [][4]rule::guard = {
	let all: [][4]rule::guard = alloc([[rule::guard::ANY...]])!;
	for (let n = 0z; n < len(kinds); n += 1) {
		const options = choices(kinds, n);
		defer free(options);
		let longer: [][4]rule::guard = [];
		for (let g .. all) {
			for (let o .. options) {
				let next = g;
				next[n] = o;
				append(longer, next)!;
			};
		};
		free(all);
		all = longer;
	};
	let some: [][4]rule::guard = [];
	for (let g .. all) {
		let asking = 0;
		for (let x .. g) {
			if (x != rule::guard::ANY) asking += 1;
		};
		if (asking <= 1) append(some, g)!;
	};
	free(all);
	return some;
};

// Whether every rule under `loose` also covers what is under `tight`.
fn looser(loose: []rule::guard, tight: []rule::guard) bool = {
	for (let i = 0z; i < len(loose); i += 1) {
		if (loose[i] != rule::guard::ANY && loose[i] != tight[i]) return false;
	};
	return true;
};

// What follows a jump is never reached.
fn unreachable(kinds: []rule::kind, halt: size) []rule::find = {
	let keep = kinds[..halt + 1];
	if (len(keep) >= 3) return [];
	let whole: []rule::bound = [];
	let kept: []rule::bound = [];
	defer free(whole);
	defer free(kept);
	rule::bind(kinds, &whole);
	rule::bind(keep, &kept);
	let f = rule::find {
		guards = alloc([rule::guard::ANY...], len(kinds))!,
		saved = rule::minus(rule::total(whole), rule::total(kept)),
		...
	};
	for (let n = 0z; n < len(keep); n += 1) {
		append(f.parts, rule::part { kind = rule::dup(keep[n]), pick = n: u8 })!;
	};
	return alloc([f])!;
};

// The best proven replacements of one window, for every guard worth having.
export fn hunt(h: *hunter, kinds: []rule::kind) []rule::find = {
	for (let n = 0z; n + 1 < len(kinds); n += 1) {
		if (rule::halts(&kinds[n])) return unreachable(kinds, n);
	};
	let old: []rule::bound = [];
	defer free(old);
	rule::bind(kinds, &old);
	let live = kinds[len(kinds) - 1].live;
	const final = &kinds[len(kinds) - 1];
	if (rule::halts(final) && rule::last(final).op == machine::op::RET) live |= machine::places::A;
	const budget = rule::total(old);
	let finds: []rule::find = [];
	let bars: []bar = [];
	defer free(bars);
	const guards = guardings(kinds);
	defer free(guards);
	for (let g &.. guards) {
		const asked = g[..len(kinds)];
		// A guard has to beat every looser rule already found.
		let most = budget;
		for (let b .. bars) {
			if (looser(b.guards[..len(kinds)], asked) && rule::sum(b.spent) < rule::sum(most)) {
				most = b.spent;
			};
		};
		const window = window { kinds = kinds, guards = asked, old = old, live = live, budget = budget, most = most };
		match (guarded(h, &window, &finds)) {
		case void => void;
		case let spent: rule::cost => append(bars, bar { guards = *g, spent = spent })!;
		};
	};
	return finds;
};

type bar = struct { guards: [4]rule::guard, spent: rule::cost };
