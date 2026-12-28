use search::word;

// Registers that last over calls stand in memory where no program can reach: an access there would fault.
export def FILE: u64 = 1 << 62;
export def REGISTERS: u64 = 5;

// Where control went. A jump is always taken, a branch only when its condition holds.
export type flow = enum u8 { ON, JUMP, BRANCH, RET };

// A memory access: the address, whether it was a whole word, and sp at that time unless it was the frame.
export type access = struct { at: u64, whole: bool, under: (void | u64) };

// The dividends and divisors seen, and the addresses used, newest first. 0 ends them.
export type division = struct { older: u32, a: u64, c: u64 };

export type journal = struct {
	recording: bool, // whether accesses are kept: the prover asks about them
	divisions: []division,
	accesses: []access,
};

export fn finish(j: *journal) void = {
	free(j.divisions);
	free(j.accesses);
};

export type state = struct {
	a: u64,
	c: u64,
	sp: u64,
	bp: u64,
	memory: u64,
	// The two words last compared, when known.
	compared: bool,
	left: u64,
	right: u64,
	// Whether the last sum overflowed, when known.
	sum: bool,
	overflowed: u64,
	ctl: flow,
	taken: u64,
	slot: i8,
	divided: u32,
	divisions: u32, // newest
};

export fn returned(s: *state) bool = s.ctl == flow::RET;

// The state with nothing known but the registers. Divisions and the flags are unknown.
export fn start(a: u64, c: u64, sp: u64, bp: u64, memory: u64) state = state {
	a = a, c = c, sp = sp, bp = bp, memory = memory,
	slot = -1, ...
};

export fn read(s: *state, r: reg) u64 = {
	switch (r) {
	case reg::A => return s.a;
	case reg::C => return s.c;
	case reg::SP => return s.sp;
	case reg::NONE => abort("no register");
	};
};

export fn write(s: *state, r: reg, v: u64) void = {
	switch (r) {
	case reg::A => s.a = v;
	case reg::C => s.c = v;
	case reg::SP => s.sp = v;
	case reg::NONE => abort("no register");
	};
};
