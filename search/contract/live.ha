// What later code may still read after each instruction of the compiler. The search relies on it, so it
// is tested: `search contract` writes a compiler whose programs ruin everything that is declared dead.
use search::machine;
use search::machine::{places, takes};

// Where the ruin of an instruction goes. A jump may arrive somewhere else, so what is dead there is ruined
// before it, and nothing stands after leaving.
export type ruin = enum u8 { AFTER, NEVER, BEFORE_JUMP_ZERO, BEFORE_JUMP };

export type promise = struct {
	name: str, // in x86.sn
	takes: takes,
	live: places,
	ruin: ruin,
};

def N: places = places::NONE;
def A: places = places::A;
def C: places = places::C;
def AC: places = places::A | places::C;
def AF: places = places::A | places::F;
def ACF: places = places::A | places::C | places::F;

fn listed(name: str, takes: takes, live: places) promise =
	promise { name = name, takes = takes, live = live, ruin = ruin::AFTER };

let all: []promise = [];

// What is not listed is never touched by a rule, and may leave anything behind. The order is that of the
// instructions in the learned table.
export fn promises() []promise = all;

@fini fn drop() void = free(all);
