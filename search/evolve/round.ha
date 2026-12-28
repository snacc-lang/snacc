// One round: hunt in the windows not yet looked at, on as many processes as asked for.
use search::hunt;
use search::index;
use search::learned;
use search::pool;
use search::rule;
use sort;

// What was found for every list of instructions ever hunted in.
type memory = struct { keys: index::index, finds: [][]rule::find };

type jobs = struct { kinds: [][]rule::kind };

fn start(context: *opaque) *opaque = alloc(hunt::new())!;

fn look(context: *opaque, worker: *opaque, job: size, out: *[]u64) void = {
	const jobs = context: *jobs;
	const finds = hunt::hunt(worker: *hunt::hunter, jobs.kinds[job]);
	rule::pack(out, finds);
	for (let f .. finds) rule::discard(f);
	free(finds);
};

fn stop(worker: *opaque) void = {
	const h = worker: *hunt::hunter;
	hunt::finish(h);
	free(h);
};

type ranked = struct { offer: learned::offer, weight: u64, order: size };

fn heavier(a: const *opaque, b: const *opaque) int = {
	const a = a: const *ranked, b = b: const *ranked;
	if (a.weight != b.weight) return if (a.weight > b.weight) -1 else 1;
	return if (a.order < b.order) -1 else if (a.order > b.order) 1 else 0;
};

type outcome = struct { new: size, offers: []learned::offer };

// The finds of these windows, the most saving first.
fn round(
	m: *memory,
	some: []common,
	t: *learned::table,
	workers: size,
) (outcome | pool::lost | pool::failed) = {
	let todo = jobs { ... };
	let members: []size = [];
	let of: []size = [];
	let key: []u64 = [];
	defer free(key);
	defer free(members);
	defer free(of);
	for (let c .. some) {
		let kinds: []rule::kind = [];
		key = key[..0];
		for (let n .. c.window) {
			const kind = learned::get(t, n) as *rule::kind;
			append(kinds, *kind)!;
			rule::pack_kind(&key, kind);
		};
		const (member, new) = index::add(&m.keys, key);
		append(of, member)!;
		if (new) {
			append(m.finds, [])!;
			append(members, member)!;
			append(todo.kinds, kinds)!;
		} else {
			free(kinds);
		};
	};
	const results = pool::map(workers, len(todo.kinds), &pool::work {
		context = &todo,
		start = &start,
		run = &look,
		stop = &stop,
	})?;
	for (let i = 0z; i < len(results); i += 1) {
		m.finds[members[i]] = rule::unpack(results[i]);
		free(results[i]);
		free(todo.kinds[i]);
	};
	free(results);
	free(todo.kinds);

	let all: []ranked = [];
	defer free(all);
	for (let i = 0z; i < len(some); i += 1) {
		for (let f &.. m.finds[of[i]]) {
			append(all, ranked {
				offer = learned::offer { window = some[i].window, find = f },
				weight = some[i].count * (f.saved.bytes + 2 * f.saved.instructions): u64,
				order = len(all),
			})!;
		};
	};
	sort::sort(all, size(ranked), &heavier)!;
	let offers: []learned::offer = [];
	for (let r .. all) append(offers, r.offer)!;
	return outcome { new = len(members), offers = offers };
};
