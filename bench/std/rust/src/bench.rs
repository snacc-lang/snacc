use std::collections::HashMap;
use std::hint::black_box;
use std::time::Instant;

struct Peer {
    name: &'static str,
    least: f64,
    answer: i64,
}

struct Ours {
    least: f64,
    middle: f64,
    answer: i64,
}

pub struct Bench {
    ours: HashMap<String, Ours>,
    inputs: String,
    only: String,
    peers: Vec<(String, Peer)>,
}

impl Bench {
    pub fn new(ours: &str, inputs: String, only: String) -> Self {
        let ours = ours
            .lines()
            .map(|line| {
                let parts: Vec<&str> = line.split(' ').collect();
                let [name, least, middle, answer] = parts[..] else { panic!("{line}") };
                let time = |text: &str| text.parse::<f64>().expect("a time") / 1000.0;
                let answer = answer.parse().expect("an answer");
                (name.to_owned(), Ours { least: time(least), middle: time(middle), answer })
            })
            .collect();
        Self { ours, inputs, only, peers: Vec::new() }
    }

    pub fn input(&self, name: &str) -> String {
        std::fs::read_to_string(format!("{}/{name}", self.inputs)).expect("an input")
    }

    /// Goes through `count` items, with the crate `peer`.
    pub fn case(&mut self, name: impl Into<String>, peer: &'static str, count: usize, mut run: impl FnMut() -> i64) {
        let name = name.into();
        if !name.contains(&self.only) || !self.ours.contains_key(&name) {
            return;
        }
        let answer = run();
        let mut timed = |rounds: u32| {
            let began = Instant::now();
            for _ in 0..rounds {
                black_box(run());
            }
            began.elapsed().as_nanos() as f64
        };
        let mut rounds = 1;
        let mut took = timed(rounds);
        while took < 200e3 {
            rounds *= 2;
            took = timed(rounds);
        }
        let samples = ((60e6 / took) as usize).clamp(7, 20_000);
        let least = (0..samples).map(|_| timed(rounds)).fold(f64::MAX, f64::min);
        let least = least / f64::from(rounds) / count as f64;
        self.peers.push((name, Peer { name: peer, least, answer }));
    }

    /// One line of a Markdown table for each case: nanoseconds for one item, the quickest peer, and
    /// how many times as long the library takes.
    pub fn print(self) {
        let mut best: HashMap<String, Peer> = HashMap::new();
        for (name, peer) in self.peers {
            if best.get(&name).is_none_or(|old| peer.least < old.least) {
                best.insert(name, peer);
            }
        }
        let mut rows: Vec<_> = best
            .into_iter()
            .map(|(name, peer)| {
                let ours = &self.ours[&name];
                (ours.least / peer.least, name, peer, ours)
            })
            .collect();
        rows.sort_by(|a, b| b.0.total_cmp(&a.0));
        println!("| Case | snacc, ns | middle | best other, ns | which | times |\n|---|---|---|---|---|---|");
        for (times, name, peer, ours) in rows {
            let differs = if ours.answer == peer.answer {
                String::new()
            } else {
                format!(" ({} and {})", ours.answer, peer.answer)
            };
            println!(
                "| {name}{differs} | {:.1} | {:.1} | {:.1} | {} | {times:.2} |",
                ours.least, ours.middle, peer.least, peer.name
            );
        }
    }
}

/// The same numbers as in `runner.sn`.
pub struct Dice(u64);

impl Dice {
    pub fn new() -> Self {
        Self(1)
    }
    pub fn next(&mut self) -> u64 {
        self.0 = self.0.wrapping_mul(6_364_136_223_846_793_005).wrapping_add(1);
        self.0 >> 1
    }
    pub fn int(&mut self) -> i64 {
        self.next() as i64
    }
    pub fn below(&mut self, most: u64) -> usize {
        ((self.next() >> 32) % most) as usize
    }
    pub fn bytes(&mut self, count: usize) -> Vec<u8> {
        (0..count).map(|_| self.below(256) as u8).collect()
    }
    pub fn ints(&mut self, count: usize) -> Vec<i64> {
        (0..count).map(|_| self.int()).collect()
    }
    pub fn places(&mut self, count: usize, most: u64) -> Vec<usize> {
        (0..count).map(|_| self.below(most)).collect()
    }
    pub fn word(&mut self, least: usize, most: usize) -> String {
        (0..least + self.below((most - least + 1) as u64)).map(|_| (b'a' + self.below(26) as u8) as char).collect()
    }
}
