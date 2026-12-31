use std::io::{Read, Write};

fn paired() -> [u8; 256] {
    let mut table: [u8; 256] = std::array::from_fn(|i| i as u8);
    for (from, to) in b"ACGTUMRWSYKVHDBN".iter().zip(b"TGCAAKYWSRMBDHVN") {
        table[*from as usize] = *to;
        table[*from as usize + 32] = *to;
    }
    table
}

fn flushed(out: &mut Vec<u8>, record: &mut Vec<u8>, table: &[u8; 256]) {
    record.reverse();
    for line in record.chunks(60) {
        out.extend(line.iter().map(|&c| table[c as usize]));
        out.push(b'\n');
    }
    record.clear();
}

fn main() -> std::io::Result<()> {
    let table = paired();
    let mut text = String::new();
    std::io::stdin().read_to_string(&mut text)?;
    let mut out = Vec::new();
    let mut record = Vec::new();
    for line in text.lines() {
        if line.starts_with('>') {
            flushed(&mut out, &mut record, &table);
            out.extend_from_slice(line.as_bytes());
            out.push(b'\n');
        } else {
            record.extend_from_slice(line.as_bytes());
        }
    }
    flushed(&mut out, &mut record, &table);
    std::io::stdout().write_all(&out)
}
