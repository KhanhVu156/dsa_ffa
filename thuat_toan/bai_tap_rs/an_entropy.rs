use std::io;

fn entropy(block: &[u8]) -> f64 {
    let mut count = [0u32; 256];
    for &b in block {
        count[usize::from(b)] += 1;
    }
    let n = block.len() as f64;
    count.iter().filter(|c| **c > 0).map(|&c| f64::from(c) / n * (n / f64::from(c)).log2()).sum()
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let hex = input.trim();
    let b: Vec<u8> =
        (0..hex.len() / 2).map(|i| u8::from_str_radix(&hex[2 * i..2 * i + 2], 16).unwrap()).collect();
    for block in b.chunks(16) {
        let h = entropy(block);
        println!("{h:.3}{}", if h >= 3.5 { " HIGH" } else { "" });
    }
}
