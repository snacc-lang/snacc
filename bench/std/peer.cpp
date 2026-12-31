// The work of the programs next to this file in C++, with the standard library and nothing else:
//   g++ -O2 -std=c++23 bench/std/peer.cpp -o bin/peer && bin/peer
// float texts use to_chars and from_chars (Ryu and Eisel-Lemire in libstdc++), sorting is
// std::stable_sort, maps are std::unordered_map, JSON and CSV are loops written here.
#include <algorithm>
#include <cctype>
#include <charconv>
#include <chrono>
#include <cstdint>
#include <cstdio>
#include <cstring>
#include <numeric>
#include <regex>
#include <string>
#include <string_view>
#include <unordered_map>
#include <unordered_set>
#include <vector>
using std::string;
using std::string_view;
using std::vector;

template <class T> static void keep(T const &value) { asm volatile("" : : "g"(&value) : "memory"); }
using std::vector;
template <class F> static void measure(const char *name, F run) {
    using clock = std::chrono::steady_clock;
    long times = 1;
    vector<double> all;
    for (;;) {
        auto begin = clock::now();
        for (long i = 0; i < times; i++) run();
        double took = std::chrono::duration<double, std::nano>(clock::now() - begin).count();
        if (took > 2e7) break;
        times *= 2;
    }
    for (int round = 0; round < 15; round++) {
        auto begin = clock::now();
        for (long i = 0; i < times; i++) run();
        double took = std::chrono::duration<double, std::nano>(clock::now() - begin).count() / times;
        all.push_back(took);
    }
    std::sort(all.begin(), all.end());
    double best = all[all.size() / 2];
    if (best > 1e6) printf("%-16s %10.2f ms\n", name, best / 1e6);
    else if (best > 1e3) printf("%-16s %10.2f us\n", name, best / 1e3);
    else printf("%-16s %10.2f ns\n", name, best);
}
static uint64_t next(uint64_t seed) { return seed * 6364136223846793005ull + 1; }
static vector<string> letters(int count, int spread) {
    uint64_t seed = 1;
    vector<string> all;
    for (int i = 0; i < count; i++) {
        string word;
        seed = next(seed);
        int size = 3 + int((seed >> 33) % spread);
        for (int k = 0; k < size; k++) {
            seed = next(seed);
            word += char('a' + (seed >> 33) % 26);
        }
        all.push_back(word);
    }
    return all;
}
static vector<string> split(string_view text, string_view by) {
    vector<string> out;
    size_t from = 0, at;
    while ((at = text.find(by, from)) != string_view::npos) {
        out.emplace_back(text.substr(from, at - from));
        from = at + by.size();
    }
    out.emplace_back(text.substr(from));
    return out;
}
static bool utf8(string_view s) {
    size_t i = 0, n = s.size();
    while (i < n) {
        if (i + 8 <= n) {
            uint64_t w;
            memcpy(&w, s.data() + i, 8);
            if (!(w & 0x8080808080808080ull)) { i += 8; continue; }
        }
        unsigned char c = s[i];
        if (c < 0x80) { i++; continue; }
        int len = c < 0xC2 ? 0 : c < 0xE0 ? 2 : c < 0xF0 ? 3 : c < 0xF5 ? 4 : 0;
        if (!len || i + len > n) return false;
        for (int k = 1; k < len; k++)
            if ((s[i + k] & 0xC0) != 0x80) return false;
        unsigned char d = s[i + 1];
        if ((c == 0xE0 && d < 0xA0) || (c == 0xED && d >= 0xA0) || (c == 0xF0 && d < 0x90) ||
            (c == 0xF4 && d >= 0x90))
            return false;
        i += len;
    }
    return true;
}
struct Writer {
    vector<char> held;
    Writer() { held.reserve(65536); }
    __attribute__((noinline)) void flush() { keep(held.size()); held.clear(); }
    void write(string_view bytes) {
        if (held.size() + bytes.size() >= 65536) flush();
        held.insert(held.end(), bytes.begin(), bytes.end());
    }
    ~Writer() { flush(); }
};
struct Row { long id; string name; double score; bool on; };

static void strings() {
    auto words = letters(12000, 10);
    vector<string> near;
    for (int i = 0; i < 1000; i++) near.push_back("common/prefix/" + words[i / 4]);
    string text, lines, mixed;
    for (size_t i = 0; i < words.size(); i++) {
        if (i) text += ' ', lines += '\n';
        text += words[i];
        lines += words[i];
    }
    for (int i = 0; i < 1024; i++) mixed += "héllo wörld, ünïcode € 𝄞 and some plain text behind it. ";
    measure("str.less", [&] { int n = 0; for (size_t i = 1; i < near.size(); i++) n += near[i - 1] < near[i]; keep(n); });
    measure("str.equal", [&] { int n = 0; for (size_t i = 1; i < near.size(); i++) n += near[i - 1] == near[i]; keep(n); });
    measure("str.find", [&] { keep(text.find("zzzzzzzzq")); });
    measure("str.find.byte", [&] { keep(text.find('|')); });
    measure("str.split", [&] { keep(split(text, " ")); });
    measure("str.words", [&] {
        vector<string> out;
        size_t from = 0;
        for (size_t i = 0; i <= text.size(); i++) {
            if (i < text.size() && !isspace((unsigned char)text[i])) continue;
            if (i > from) out.emplace_back(text.substr(from, i - from));
            from = i + 1;
        }
        keep(out);
    });
    measure("str.lines", [&] { keep(split(lines, "\n")); });
    measure("str.replace", [&] {
        string out;
        size_t from = 0, at;
        while ((at = text.find('e', from)) != string::npos) {
            out.append(text, from, at - from);
            out += 'E';
            from = at + 1;
        }
        out.append(text, from, string::npos);
        keep(out);
    });
    measure("str.count", [&] { int n = 0; for (size_t at = 0; (at = text.find("th", at)) != string::npos; at += 2) n++; keep(n); });
    measure("str.lower", [&] { string out = text; for (auto &c : out) if (c >= 'A' && c <= 'Z') c ^= 32; keep(out); });
    measure("str.join", [&] {
        size_t size = 0;
        for (auto &w : words) size += w.size() + 2;
        string out;
        out.reserve(size);
        for (size_t i = 0; i < words.size(); i++) { if (i) out += ", "; out += words[i]; }
        keep(out);
    });
    measure("utf8.ascii", [&] { keep(utf8(text)); });
    measure("utf8.mixed", [&] { keep(utf8(mixed)); });
    measure("utf8.count", [&] { size_t n = 0; for (unsigned char c : mixed) n += (c & 0xC0) != 0x80; keep(n); });
    string piece = "8 bytes\n";
    measure("io.write", [&] { Writer out; for (int i = 0; i < 10000; i++) { out.write(piece); asm volatile("" : : "r"(&out) : "memory"); } });
}
static void lists() {
    uint64_t seed = 1;
    vector<long> random;
    for (int i = 0; i < 100000; i++) {
        seed = next(seed);
        random.push_back(long(seed >> 1) - 0x3FFFFFFFFFFFFFFFl);
    }
    auto sorted = [](auto const &v) { auto out = v; std::stable_sort(out.begin(), out.end()); return out; };
    auto nearly = sorted(random);
    for (int i = 0; i < 100; i++) std::swap(nearly[i * 997], nearly[i * 991 + 7]);
    vector<long> few;
    vector<double> floats;
    vector<string> words;
    vector<std::pair<long, long>> pairs;
    for (long n : random) few.push_back(n & 15), floats.push_back(n / 1024.0), pairs.push_back({n & 0xFFFF, n});
    for (int i = 0; i < 20000; i++) words.push_back("item " + std::to_string(random[i] & 0xFFFFF));
    measure("fill.u8", [&] { keep(vector<uint8_t>(65536, 7)); });
    measure("fill.int", [&] { keep(vector<long>(65536, 7)); });
    measure("fill.f32", [&] { keep(vector<float>(65536, 1.5f)); });
    measure("list.push", [&] { vector<long> out; for (int i = 0; i < 65536; i++) out.push_back(i); keep(out); });
    measure("list.sum", [&] { keep(std::accumulate(few.begin(), few.end(), 0l)); });
    measure("list.max", [&] { keep(*std::max_element(random.begin(), random.end())); });
    measure("list.has", [&] { keep(std::find(few.begin(), few.end(), -1) != few.end()); });
    measure("list.map", [&] { vector<long> out; out.reserve(few.size()); for (long n : few) out.push_back(n + 1); keep(out); });
    measure("sort.random", [&] { auto v = random; std::sort(v.begin(), v.end()); keep(v); });
    measure("sort.nearly", [&] { auto v = nearly; std::sort(v.begin(), v.end()); keep(v); });
    measure("sort.few", [&] { auto v = few; std::sort(v.begin(), v.end()); keep(v); });
    measure("sort.floats", [&] { auto v = floats; std::sort(v.begin(), v.end()); keep(v); });
    measure("sort.strs", [&] { keep(sorted(words)); });
    measure("sort.pairs", [&] { keep(sorted(pairs)); });
    measure("sort.by", [&] { auto v = random; std::stable_sort(v.begin(), v.end(), [](long a, long b) { return a < b; }); keep(v); });
}
static void maps() {
    uint64_t seed = 1;
    vector<long> keys, others;
    vector<string> names;
    for (int i = 0; i < 10000; i++) {
        seed = next(seed);
        keys.push_back(long(seed >> 1));
        seed = next(seed);
        others.push_back(long(seed >> 1));
        names.push_back("key number " + std::to_string(seed >> 40));
    }
    std::unordered_map<long, long> ints;
    std::unordered_map<string, long> texts;
    for (size_t i = 0; i < keys.size(); i++) ints[keys[i]] = i, texts[names[i]] = i;
    std::unordered_set<long> one(keys.begin(), keys.end()), half(keys.begin(), keys.begin() + 5000);
    measure("map.insert", [&] { std::unordered_map<long, long> out; for (long k : keys) out[k] = 1; keep(out.size()); });
    measure("map.hit", [&] { long s = 0; for (long k : keys) { auto it = ints.find(k); if (it != ints.end()) s += it->second; } keep(s); });
    measure("map.miss", [&] { long s = 0; for (long k : others) s += ints.count(k); keep(s); });
    measure("map.str", [&] { long s = 0; for (auto &n : names) { auto it = texts.find(n); if (it != texts.end()) s += it->second; } keep(s); });
    measure("map.count", [&] { std::unordered_map<long, long> out; for (long k : keys) out[k & 255] += 1; keep(out.size()); });
    measure("set.extend", [&] { auto out = half; out.insert(one.begin(), one.end()); keep(out.size()); });
}
template <class T> static vector<T> array(const string &text) {
    vector<T> out;
    const char *at = text.data() + 1, *end = text.data() + text.size() - 1;
    while (at < end) {
        T n{};
        at = std::from_chars(at, end, n).ptr + 1;
        out.push_back(n);
    }
    return out;
}
template <class T> static string show(T n) {
    char room[32];
    return string(room, std::to_chars(room, room + 32, n).ptr);
}
template <class T> static string join(const vector<T> &all) {
    string out = "[";
    char room[32];
    for (size_t i = 0; i < all.size(); i++) {
        if (i) out += ',';
        out.append(room, std::to_chars(room, room + 32, all[i]).ptr);
    }
    return out + "]";
}
static void numbers() {
    uint64_t seed = 1;
    vector<long> ints;
    vector<double> floats;
    vector<Row> rows;
    for (int i = 0; i < 10000; i++) {
        seed = next(seed);
        ints.push_back(long(seed >> (1 + (seed >> 58) % 63)));
        floats.push_back(double(seed >> 40) / 1000.0);
        if (i < 1000) rows.push_back({i, "row " + std::to_string(i), floats[i], i % 2 == 0});
    }
    vector<string> int_texts, float_texts, hard;
    for (long n : ints) int_texts.push_back(show(n));
    for (double x : floats) float_texts.push_back(show(x)), hard.push_back(show(x / 3.0));
    auto int_list = join(ints), float_list = join(floats);
    auto print_rows = [&] {
        string out = "[";
        for (auto &r : rows) {
            if (out.size() > 1) out += ',';
            out += "{\"id\":" + show(r.id) + ",\"name\":\"" + r.name + "\",\"score\":" + show(r.score) +
                   ",\"on\":" + (r.on ? "true" : "false") + "}";
        }
        return out + "]";
    };
    auto print_csv = [&] {
        string out = "id,name,score,on\n";
        for (auto &r : rows) out += show(r.id) + "," + r.name + "," + show(r.score) + "," + (r.on ? "True" : "False") + "\n";
        return out;
    };
    auto row_list = print_rows();
    auto table = print_csv();
    string words;
    for (int i = 0; i < 500; i++) words += "one two three four five six seven eight nine ten ";
    std::regex number("[a-z]+ (three|seven) ");
    measure("int.print", [&] { string out; char room[32]; for (long n : ints) out.append(room, std::to_chars(room, room + 32, n).ptr); keep(out); });
    measure("int.parse", [&] { uint64_t s = 0; for (auto &t : int_texts) { long n = 0; std::from_chars(t.data(), t.data() + t.size(), n); s += n; } keep(s); });
    measure("float.print", [&] { size_t s = 0; for (double x : floats) s += show(x).size(); keep(s); });
    auto parse = [](const vector<string> &all) { double s = 0; for (auto &t : all) { double x = 0; std::from_chars(t.data(), t.data() + t.size(), x); s += x; } keep(s); };
    measure("float.parse", [&] { parse(float_texts); });
    measure("float.long", [&] { parse(hard); });
    measure("json.ints", [&] { keep(array<long>(int_list)); });
    measure("json.floats", [&] { keep(array<double>(float_list)); });
    measure("json.rows", [&] {
        vector<Row> out;
        const char *at = row_list.data() + 1, *end = row_list.data() + row_list.size() - 1;
        while (at < end) {
            Row r;
            at = std::from_chars(at + 6, end, r.id).ptr + 9;
            const char *stop = (const char *)memchr(at, '"', end - at);
            r.name.assign(at, stop);
            at = std::from_chars(stop + 10, end, r.score).ptr + 6;
            r.on = *at == 't';
            at += (r.on ? 4 : 5) + 2;
            out.push_back(std::move(r));
        }
        keep(out);
    });
    measure("json.print.ints", [&] { keep(join(ints)); });
    measure("json.print.rows", [&] { keep(print_rows()); });
    measure("csv.parse", [&] {
        vector<Row> out;
        auto all = split(table, "\n");
        for (size_t i = 1; i + 1 < all.size(); i++) {
            auto c = split(all[i], ",");
            Row r;
            std::from_chars(c[0].data(), c[0].data() + c[0].size(), r.id);
            r.name = std::move(c[1]);
            std::from_chars(c[2].data(), c[2].data() + c[2].size(), r.score);
            r.on = c[3] == "True";
            out.push_back(std::move(r));
        }
        keep(out);
    });
    measure("csv.print", [&] { keep(print_csv()); });
    measure("regex.count", [&] { keep(std::distance(std::sregex_iterator(words.begin(), words.end(), number), std::sregex_iterator())); });
}
int main() {
    strings();
    lists();
    maps();
    numbers();
}
