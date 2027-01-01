use crate::bench::{Bench, Dice};
use memchr::memmem::{self, Finder};
use regex::Regex;
use std::hint::black_box;

pub fn all(bench: &mut Bench) {
    let novel = bench.input("sherlock.txt");
    let russian = bench.input("ru-sampled.txt");
    let chinese = bench.input("zh-sampled.txt");
    let lines: Vec<&str> = novel.lines().collect();
    let mut dice = Dice::new();
    let words: Vec<String> = (0..10_000).map(|_| dice.word(3, 12)).collect();
    let words: Vec<&str> = words.iter().map(String::as_str).collect();
    checks(bench, &novel, &russian, &chinese, &words, &lines);
    searches(bench, &novel, &words, &lines);
    changes(bench, &novel, &words, &lines);
    patterns(bench, &novel, &lines);
}

fn checks(bench: &mut Bench, novel: &str, russian: &str, chinese: &str, words: &[&str], lines: &[&str]) {
    let short: Vec<&str> = russian.lines().collect();
    for (name, all) in
        [("utf8.valid.word", words), ("utf8.valid.line", lines), ("utf8.valid.line.ru", &short[..])]
    {
        bench.case(name, "simdutf8", all.len(), || {
            all.iter().filter(|t| simdutf8::basic::from_utf8(t.as_bytes()).is_ok()).count() as i64
        });
        bench.case(name, "std", all.len(), || {
            all.iter().filter(|t| std::str::from_utf8(t.as_bytes()).is_ok()).count() as i64
        });
    }
    for (name, all) in [("utf8.valid.en", novel), ("utf8.valid.ru", russian), ("utf8.valid.zh", chinese)] {
        bench.case(name, "simdutf8", 1, || i64::from(simdutf8::basic::from_utf8(all.as_bytes()).is_ok()));
    }
    bench.case("utf8.count.ru", "bytecount", 1, || bytecount::num_chars(russian.as_bytes()) as i64);
    bench.case("utf8.chars.ru", "std", 1, || russian.chars().map(|c| c.len_utf8() as i64).sum());
    let near: Vec<String> = words.iter().map(|w| format!("common/prefix/{w}")).collect();
    let count = near.len() - 1;
    bench.case("str.less", "std", count, || near.windows(2).filter(|w| w[0] < w[1]).count() as i64);
    bench.case("str.equal", "std", count, || near.windows(2).filter(|w| w[0] == w[1]).count() as i64);
    let again: Vec<String> = words.iter().map(|w| (*w).to_owned()).collect();
    bench.case("str.equal.same", "std", words.len(), || {
        words.iter().zip(&again).filter(|(a, b)| **a == b.as_str()).count() as i64
    });
    bench.case("str.starts", "std", near.len(), || {
        near.iter().filter(|t| t.starts_with(black_box("common/"))).count() as i64
    });
}

fn searches(bench: &mut Bench, novel: &str, words: &[&str], lines: &[&str]) {
    for (name, all) in [("find.byte.word", words), ("find.byte.line", lines)] {
        bench.case(name, "memchr", all.len(), || {
            all.iter().filter_map(|t| memchr::memchr(black_box(b'q'), t.as_bytes())).sum::<usize>() as i64
        });
    }
    bench.case("find.byte.novel", "memchr", 1, || i64::from(memchr::memchr(b'~', novel.as_bytes()).is_some()));
    for (name, all, what) in [("find.str.word", words, "th"), ("find.str.line", lines, "the")] {
        bench.case(name, "memchr", all.len(), || {
            all.iter().filter_map(|t| memmem::find(t.as_bytes(), black_box(what).as_bytes())).sum::<usize>() as i64
        });
        // One searcher for all of them, which snacc has no name for.
        bench.case(name, "std", all.len(), || {
            all.iter().filter_map(|t| t.find(black_box(what))).sum::<usize>() as i64
        });
    }
    bench.case("find.str.none", "memchr", 1, || {
        i64::from(memmem::find(novel.as_bytes(), b"Sherlock Gnomes").is_some())
    });
    for (name, what) in [("count.str.rare", "Sherlock Holmes"), ("count.str.often", "the")] {
        bench.case(name, "memchr", 1, || Finder::new(what).find_iter(novel.as_bytes()).count() as i64);
    }
    bench.case("count.byte", "bytecount", 1, || bytecount::count(novel.as_bytes(), b'e') as i64);
    bench.case("find.last", "memchr", lines.len(), || {
        lines.iter().filter_map(|t| memchr::memrchr(b' ', t.as_bytes())).sum::<usize>() as i64
    });
}

fn changes(bench: &mut Bench, novel: &str, words: &[&str], lines: &[&str]) {
    let long = |all: &mut dyn Iterator<Item = &str>| all.filter(|t| t.len() > 3).count() as i64;
    bench.case("split.loop", "std", 1, || novel.split(' ').filter(|t| t.len() > 3).count() as i64);
    bench.case("split.loop", "memchr", 1, || {
        let (mut at, mut sum) = (0, 0);
        for end in memchr::memchr_iter(b' ', novel.as_bytes()) {
            sum += i64::from(end - at > 3);
            at = end + 1;
        }
        sum + i64::from(novel.len() - at > 3)
    });
    bench.case("split.list", "std", 1, || black_box(novel.split(' ').collect::<Vec<_>>()).len() as i64);
    bench.case("split.two", "std", 1, || novel.split(", ").filter(|t| t.len() > 3).count() as i64);
    bench.case("split.words", "std", 1, || novel.split_ascii_whitespace().filter(|t| t.len() > 3).count() as i64);
    bench.case("split.lines", "std", 1, || long(&mut novel.lines()));
    bench.case("replace.byte", "std", 1, || black_box(novel.replace('e', "E")).len() as i64);
    bench.case("replace.str", "std", 1, || black_box(novel.replace("the", "a")).len() as i64);
    bench.case("lower.novel", "std", 1, || black_box(novel.to_ascii_lowercase()).len() as i64);
    bench.case("lower.word", "std", words.len(), || {
        words.iter().map(|t| i64::from(black_box(t.to_ascii_lowercase()).as_bytes()[0])).sum()
    });
    bench.case("upper.line", "std", lines.len(), || {
        lines.iter().map(|t| black_box(t.to_ascii_uppercase()).len() as i64).sum()
    });
    bench.case("trim.line", "std", lines.len(), || lines.iter().map(|t| t.trim_ascii().len() as i64).sum());
    bench.case("join", "std", 1, || black_box(words.join(", ")).len() as i64);
    bench.case("format", "std", words.len(), || {
        words.iter().enumerate().map(|(i, w)| black_box(format!("{w}: {i} of {}", black_box(7))).len() as i64).sum()
    });
    bench.case("push.str", "std", words.len(), || {
        let mut out = String::new();
        for one in words {
            out.push_str(one);
            out.push(' ');
        }
        black_box(out).len() as i64
    });
    bench.case("count.words", "hashbrown", 1, || {
        let mut counts: hashbrown::HashMap<&str, i64> = hashbrown::HashMap::new();
        for one in novel.split_ascii_whitespace() {
            *counts.entry(one).or_insert(0) += 1;
        }
        counts.len() as i64
    });
}

fn patterns(bench: &mut Bench, novel: &str, lines: &[&str]) {
    for (name, pattern) in [
        ("literals", "Sherlock|Holmes|Watson|Irene|Adler"),
        ("caseless", "(?i)sherlock holmes"),
        ("ending", "[a-z]+ing"),
        ("before", r"\w+\s+Holmes"),
        ("word", r"\b\w+\b"),
        ("around", "Holmes.{0,25}Watson|Watson.{0,25}Holmes"),
        ("digits", "[0-9]+"),
    ] {
        let it = Regex::new(pattern).unwrap();
        bench.case(format!("regex.{name}"), "regex", 1, || it.find_iter(novel).count() as i64);
    }
    let sentence = Regex::new(r"^\w+ .*[.,]$").unwrap();
    bench.case("regex.line", "regex", lines.len(), || {
        lines.iter().filter(|t| sentence.is_match(t)).count() as i64
    });
    let dates: Vec<String> = Dice::new()
        .places(1000, 9000)
        .into_iter()
        .map(|n| format!("on {}-{}-{} it was", 1000 + n, 10 + n % 90, 10 + n % 89))
        .collect();
    let dated = Regex::new("([0-9]{4})-([0-9]{2})-([0-9]{2})").unwrap();
    bench.case("regex.captures", "regex", dates.len(), || {
        dates.iter().filter_map(|t| Some(dated.captures(t)?.get(3)?.end() as i64)).sum()
    });
    bench.case("regex.parse", "regex", 1, || {
        Regex::new("([a-z]+)@([a-z]+)[.]com").unwrap().captures_len() as i64 - 1
    });
}
