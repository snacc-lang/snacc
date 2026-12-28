use reference::tree;
use strings;

fn node(n: *tree::node, depth: size) void = {
	const d = depth + 1;
	match (n.kind) {
	case let x: tree::number =>
		head(n, depth, "number"); put(" ", x.value); end();
	case let x: tree::character =>
		head(n, depth, "character"); put(" ", x.value: u32); end();
	case let x: tree::content =>
		head(n, depth, "content"); put(" ", strings::fromutf8_unsafe(x.path)); end();
	case let x: tree::quote =>
		head(n, depth, "quote"); put(" ", len(x.blocks)); end();
		for (let i = 0z; i < len(x.runs); i += 1) {
			begin(d, "run"); hex(x.runs[i]); end();
			if (i < len(x.blocks)) {
				node(x.blocks[i], d);
			};
		};
	case let x: tree::name =>
		head(n, depth, "name"); put(" ", x.name); end();
	case let x: tree::capital =>
		head(n, depth, "capital"); put(" ", x.name); end();
	case tree::blank =>
		head(n, depth, "blank"); end();
	case let x: tree::group =>
		head(n, depth, "group"); end();
		items(x.items, d);
	case let x: tree::list =>
		head(n, depth, "list"); end();
		all(x.items, d);
	case let x: tree::parens =>
		head(n, depth, "parens"); end();
		node(x.of, d);
	case let x: tree::block =>
		head(n, depth, "block"); end();
		all(x.lines, d);
	case let x: tree::function =>
		head(n, depth, "function"); put(" ", len(x.params)); end();
		all(x.params, d);
		maybe(x.gives, d);
		node(x.body, d);
	case let x: tree::param =>
		head(n, depth, "param"); put(" ", x.name);
		if (x.type_ == null) {
			put(" ", how(x.how));
		};
		end();
		maybe(x.type_, d);
	case let x: tree::part =>
		head(n, depth, "part"); put(" ", x.name); end();
		node(x.of, d);
	case let x: tree::index =>
		head(n, depth, "index"); end();
		node(x.of, d);
		node(x.which, d);
	case let x: tree::call =>
		head(n, depth, "call"); end();
		node(x.of, d);
		items(x.items, d);
	case let x: tree::pass =>
		head(n, depth, "pass"); end();
		node(x.of, d);
	case let x: tree::lend =>
		head(n, depth, "lend"); put(" ", x.changes); end();
		node(x.of, d);
	case let x: tree::negate =>
		head(n, depth, "negate"); end();
		node(x.a, d);
	case let x: tree::not =>
		head(n, depth, "not"); end();
		node(x.a, d);
	case let x: tree::both =>
		head(n, depth, "both"); end();
		node(x.a, d);
		node(x.b, d);
	case let x: tree::either =>
		head(n, depth, "either"); end();
		node(x.a, d);
		node(x.b, d);
	case let x: tree::operator =>
		head(n, depth, "operator"); put(" ", sign(x.op)); end();
		node(x.a, d);
		node(x.b, d);
	case let x: tree::range =>
		head(n, depth, "range"); end();
		node(x.a, d);
		node(x.b, d);
	case let x: tree::fits =>
		head(n, depth, "fits"); end();
		node(x.value, d);
		node(x.pattern, d);
	case let x: tree::choose =>
		head(n, depth, "choose"); end();
		node(x.value, d);
		all(x.choices, d);
	case let x: tree::choice =>
		head(n, depth, "choice"); end();
		node(x.pattern, d);
		maybe(x.test, d);
		node(x.value, d);
	case let x: tree::return_ =>
		head(n, depth, "return"); end();
		maybe(x.value, d);
	case tree::break_ =>
		head(n, depth, "break"); end();
	case tree::continue_ =>
		head(n, depth, "continue"); end();
	case let x: tree::variable =>
		head(n, depth, "variable"); put(" ", x.name); end();
		maybe(x.type_, d);
		node(x.value, d);
	case let x: tree::define =>
		head(n, depth, "define"); end();
		node(x.left, d);
		maybe(x.type_, d);
		node(x.value, d);
		maybe(x.otherwise, d);
	case let x: tree::change =>
		head(n, depth, "change"); end();
		node(x.place, d);
		node(x.value, d);
	case let x: tree::arm =>
		head(n, depth, "arm"); end();
		node(x.test, d);
		node(x.value, d);
	case let x: tree::if_ =>
		head(n, depth, "if"); end();
		node(x.test, d);
		node(x.body, d);
		maybe(x.other, d);
	case let x: tree::loop =>
		head(n, depth, "loop"); end();
		maybe(x.test, d);
		node(x.body, d);
	case let x: tree::each =>
		head(n, depth, "each"); end();
		node(x.left, d);
		node(x.over, d);
		node(x.body, d);
	case let x: tree::bind =>
		head(n, depth, "bind"); put(" ", x.name); end();
	case tree::any_ =>
		head(n, depth, "any"); end();
	case let x: tree::literal =>
		head(n, depth, "literal");
		match (x.value) {
		case let v: i64 => put(" Int ", v);
		case let v: u8 => put(" Byte ", v: u32);
		case let v: []u8 => put(" Text"); hex(v);
		};
		end();
	case let x: tree::shape =>
		head(n, depth, "shape"); path(x.path);
		match (x.items) {
		case let found: *[]tree::item =>
			put(" /", len(*found)); end();
			items(*found, d);
		case null =>
			put(" /-"); end();
		};
	case let x: tree::parts =>
		head(n, depth, "parts"); end();
		items(x.items, d);
	case let x: tree::ways =>
		head(n, depth, "ways"); end();
		all(x.ways, d);
	case let x: tree::named_type =>
		head(n, depth, "named_type"); path(x.path);
		match (x.items) {
		case let found: *[]tree::item =>
			put(" /", len(*found)); end();
			items(*found, d);
		case null =>
			put(" /-"); end();
		};
	case let x: tree::group_type =>
		head(n, depth, "group_type"); end();
		items(x.items, d);
	case let x: tree::arrow =>
		head(n, depth, "arrow"); put(" ", len(x.params)); end();
		all(x.params, d);
		node(x.gives, d);
	case let x: tree::ref_type =>
		head(n, depth, "ref"); put(" ", x.changes); end();
		node(x.of, d);
	case let x: tree::any_type =>
		head(n, depth, "any_type"); end();
		node(x.of, d);
	case let x: tree::self_type =>
		head(n, depth, "self_type"); put(" ", how(x.how)); end();
	case let x: tree::either_type =>
		head(n, depth, "either_type"); end();
		all(x.kinds, d);
	case let x: tree::file =>
		head(n, depth, "file"); end();
		all(x.items, d);
	case let x: tree::use_ =>
		head(n, depth, "use"); path(x.path); end();
	case let x: tree::kind_of =>
		head(n, depth, "kind_of"); put(" ", x.name); bounds(x.of); end();
		faces(x.of, d);
		node(x.type_, d);
		all(x.members, d);
	case let x: tree::adds =>
		head(n, depth, "adds"); path(x.path); bounds(x.of); end();
		faces(x.of, d);
		all(x.members, d);
	case let x: tree::interface =>
		head(n, depth, "interface"); put(" ", x.name); bounds(x.of); end();
		faces(x.of, d);
		all(x.members, d);
	case let x: tree::member =>
		head(n, depth, "member"); put(" ", x.name); end();
		node(x.type_, d);
	case let x: tree::named =>
		head(n, depth, "named"); put(" ", x.name); bounds(x.of); end();
		faces(x.of, d);
		maybe(x.type_, d);
		node(x.value, d);
	};
};
