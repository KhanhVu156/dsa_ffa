use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let v: Vec<i64> = input.split_whitespace().map(|x| x.parse().unwrap()).collect();
    let (h, x) = v[2..].split_at(v[0] as usize);
    let out: Vec<String> = (0..x.len())
        .map(|n| {
            // The newest sample meets the first coefficient.
            let sum: i64 = h.iter().zip(x[..=n].iter().rev()).map(|(a, b)| a * b).sum();
            ((sum + (1 << 14)) >> 15).clamp(-32768, 32767).to_string()
        })
        .collect();
    println!("{}", out.join(" "));
}
