// The compiler's source as the compiler reads it: main first, every other file after a line with its name.
use fmt;
use fs;
use io;
use os;
use sort;
use sort::cmp;
use strings;

export type failed = !(unusable | nomem);

// What could not be done with a path, and why.
export type unusable = !struct { path: str, why: str };

fn no(path: str, why: str) failed = unusable { path = strings::dup(path)!, why = why };

// The error as a sentence. Valid until the program ends.
export fn say(e: failed) str = {
	match (e) {
	case let u: unusable => return fmt::asprintf("{}: {}", u.path, u.why)!;
	case nomem => return "out of memory";
	};
};

// A file by its module path.
export type file = struct { name: str, text: str };

export type files = []file;

export fn finish(all: files) void = {
	for (let f .. all) {
		free(f.name);
		free(f.text);
	};
	free(all);
};

export fn read(path: str) ([]u8 | failed) = {
	const f = match (os::open(path)) {
	case let f: io::file => yield f;
	case let e: fs::error => return no(path, fs::strerror(e));
	};
	defer io::close(f): void;
	match (io::drain(f)) {
	case let content: []u8 => return content;
	case let e: io::error => return no(path, io::strerror(e));
	};
};

export fn write(path: str, content: []u8, mode: fs::mode) (void | failed) = {
	const f = match (os::create(path, mode)) {
	case let f: io::file => yield f;
	case let e: fs::error => return no(path, fs::strerror(e));
	};
	defer io::close(f): void;
	match (io::writeall(f, content)) {
	case size => void;
	case let e: io::error => return no(path, io::strerror(e));
	};
	match (os::chmod(path, mode)) {
	case void => void;
	case let e: fs::error => return no(path, fs::strerror(e));
	};
};

// Names of a directory, in the order Python sorts paths: one part after the other.
export fn listed(path: str) ([]fs::dirent | failed) = {
	const entries = match (os::readdir(path)) {
	case let e: []fs::dirent => yield e;
	case let e: fs::error => return no(path, fs::strerror(e));
	case nomem => return nomem;
	};
	sort::sort(entries, size(fs::dirent), &by_name)!;
	return entries;
};

fn by_name(a: const *opaque, b: const *opaque) int =
	cmp::strs(&(a: const *fs::dirent).name, &(b: const *fs::dirent).name);

fn text(path: str) (str | failed) = {
	const raw = read(path)?;
	return strings::fromutf8_unsafe(raw);
};

// The .sn files under a directory, each named by its path from there without the ending, and the .txt files that they hold, with it.
fn walk(dir: str, under: str, out: *files) (void | failed) = {
	const entries = listed(dir)?;
	defer fs::dirents_free(entries);
	for (let e .. entries) {
		if (e.name == "." || e.name == "..") continue;
		const path = strings::join("/", dir, e.name)!;
		defer free(path);
		const mode = match (os::stat(path)) {
		case let s: fs::filestat => yield s.mode;
		case let e: fs::error => return no(path, fs::strerror(e));
		};
		if (fs::isdir(mode)) {
			const deeper = strings::concat(under, e.name, "/")!;
			defer free(deeper);
			walk(path, deeper, out)?;
		} else if (strings::hassuffix(e.name, ".sn")) {
			const name = strings::concat(under, strings::trimsuffix(e.name, ".sn"))!;
			append(out, file { name = name, text = text(path)? })!;
		} else if (strings::hassuffix(e.name, ".txt")) {
			append(out, file { name = strings::concat(under, e.name)!, text = text(path)? })!;
		};
	};
};

export fn load(root: str) (files | failed) = {
	const top = strings::join("/", root, "compiler")!;
	defer free(top);
	let out: files = [];
	walk(top, "", &out)?;
	return out;
};

export fn get(all: files, name: str) (str | void) = {
	for (let f .. all) {
		if (f.name == name) return f.text;
	};
};

// The same files with one of them saying something else. Only the list is new.
export fn with(all: files, name: str, content: str) files = {
	let out: files = alloc(all...)!;
	for (let f &.. out) {
		if (f.name == name) {
			f.text = content;
			return out;
		};
	};
	append(out, file { name = name, text = content })!;
	return out;
};

fn part(out: *[]u8, name: str, content: str) void = {
	append(out, strings::toutf8("\n--- ")...)!;
	// What is held as a text comes with its ending, and in quotes.
	const line = if (strings::contains(name, ".")) fmt::asprintf("\"{}\"\n", name)! else fmt::asprintf("{}.sn\n", name)!;
	defer free(line);
	append(out, strings::toutf8(line)...)!;
	append(out, strings::toutf8(content)...)!;
};

// Core stands right after main, then its parts, the files under core/. A part is called core+name there, which no file of a
// program can be. All of it is taken from the files when they have a core, and else from `other`.
export fn bundle(all: files, main: str, other: files) []u8 = {
	let out: []u8 = [];
	append(out, strings::toutf8(main)...)!;
	const core = if (get(all, "core") is str) all else other;
	part(&out, "core", get(core, "core") as str);
	for (let f .. core) {
		if (!strings::hasprefix(f.name, "core/")) continue;
		const name = strings::concat("core+", strings::trimprefix(f.name, "core/"))!;
		defer free(name);
		part(&out, name, f.text);
	};
	for (let f .. all) {
		if (f.name != "main" && f.name != "core" && !strings::hasprefix(f.name, "core/")) part(&out, f.name, f.text);
	};
	return out;
};
