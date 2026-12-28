// What reading gives: a tree of nodes, or a refusal with its place.
use fmt;

// A line and a column, both from 1.
export type place = struct { line: size, column: size };

// The program is not snacc. Carries a stable code, a sentence and a place.
export type refused = !struct { code: code, text: str, at: place, file: str };

export fn refuse(code: code, text: str, at: place) refused = refused { code = code, text = text, at = at, file = "" };

// Writes a refusal the way every judge says it. The caller frees it.
export fn words(r: refused) str =
	fmt::asprintf("{}:{}: {} [{}]", r.at.line, r.at.column, r.text, spelled(r.code))!;

export type node = struct {
	at: place,
	kind: kind,
	// What the checker found out and the runner needs.
	read: bool,         // a reference stands here and its value is meant
	byte: bool,         // a number that is a Byte
	names: []str,       // of the parts of a made value, in their order
	real: str,          // the alternative a capital name stands for
	made: nullable *opaque, // the declaration it belongs to
};

// An item of a call, a group or a shape. Without a name it is "".
export type item = struct { name: str, value: *node };
// A type parameter and the interfaces it is bound to.
export type bound = struct { name: str, by: []*node };
export type how = enum { VALUE, READS, CHANGES };

// Expressions.
export type number = struct { value: i64 };
export type character = struct { value: u8 };
// Runs of bytes and blocks take turns, a run first and last.
// What another file holds, as a text.
export type content = struct { path: []u8 };
export type quote = struct { runs: [][]u8, blocks: []*node };
export type name = struct { name: str };
export type capital = struct { name: str };
export type blank = void;
export type group = struct { items: []item };
export type list = struct { items: []*node };
export type parens = struct { of: *node };
export type block = struct { lines: []*node };
export type function = struct { params: []*node, gives: nullable *node, body: *node };
// `type_` is null for self, and `how` only means something then.
export type param = struct { name: str, type_: nullable *node, how: how };
export type part = struct { of: *node, name: str };
export type index = struct { of: *node, which: *node };
export type call = struct { of: *node, items: []item };
export type pass = struct { of: *node };
export type lend = struct { changes: bool, of: *node };
export type negate = struct { a: *node };
export type not = struct { a: *node };
export type both = struct { a: *node, b: *node };
export type either = struct { a: *node, b: *node };
export type sign = enum { ADD, SUBTRACT, MULTIPLY, DIVIDE, REMAINDER, SAME, DIFFERENT, LESS, MORE, AT_MOST, AT_LEAST };
export type operator = struct { op: sign, a: *node, b: *node };
export type range = struct { a: *node, b: *node };
export type fits = struct { value: *node, pattern: *node };
export type choose = struct { value: *node, choices: []*node };
export type choice = struct { pattern: *node, test: nullable *node, value: *node };
export type return_ = struct { value: nullable *node };
export type break_ = void;
export type continue_ = void;

// Lines.
export type variable = struct { name: str, type_: nullable *node, value: *node };
export type define = struct { left: *node, type_: nullable *node, value: *node, otherwise: nullable *node };
export type change = struct { place: *node, value: *node };
export type arm = struct { test: *node, value: *node };
export type if_ = struct { test: *node, body: *node, other: nullable *node };
export type loop = struct { test: nullable *node, body: *node };
export type each = struct { left: *node, over: *node, body: *node };

// Patterns.
export type bind = struct { name: str };
export type any_ = void;
export type literal = struct { value: (i64 | u8 | []u8) };
// `items` is null for an alternative that holds nothing.
export type shape = struct { path: []str, items: nullable *[]item };
export type parts = struct { items: []item };
export type ways = struct { ways: []*node };

// Types.
export type named_type = struct { path: []str, items: nullable *[]item };
export type group_type = struct { items: []item };
export type arrow = struct { params: []*node, gives: *node };
export type ref_type = struct { changes: bool, of: *node };
export type any_type = struct { of: *node };
export type self_type = struct { how: how };
export type either_type = struct { kinds: []*node };

// Files.
export type file = struct { items: []*node };
export type use_ = struct { path: []str };
export type kind_of = struct { name: str, of: []bound, type_: *node, members: []*node };
// Functions for a type that is defined elsewhere.
export type adds = struct { path: []str, of: []bound, members: []*node };
export type interface = struct { name: str, of: []bound, members: []*node };
export type member = struct { name: str, type_: *node };
export type named = struct { name: str, of: []bound, type_: nullable *node, value: *node };
export type test_ = struct { name: []u8, body: *node };

export type kind = (number | character | quote | content | name | capital | blank | group | list | parens | block | function | param |
	part | index | call | pass | lend | negate | not | both | either | operator | range | fits | choose | choice |
	return_ | break_ | continue_ | variable | define | change | arm | if_ | loop | each |
	bind | any_ | literal | shape | parts | ways |
	named_type | group_type | arrow | ref_type | any_type | self_type | either_type |
	file | use_ | kind_of | adds | interface | member | named | test_);

// Nodes are never freed: a judge reads one program and ends.
export fn new(at: place, kind: kind) *node = alloc(node { at = at, kind = kind, ... })!;
