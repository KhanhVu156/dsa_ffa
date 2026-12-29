use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let v: Vec<i32> = input.split_whitespace().map(|x| x.parse().unwrap()).collect();
    let iq: Vec<(i32, i32)> = v[2..].chunks_exact(2).map(|p| (p[0], p[1])).collect();
    let bits: Vec<bool> = iq
        .chunks_exact(v[0] as usize)
        .map(|symbol| {
            let turn: i32 = symbol.windows(2).map(|w| w[0].0 * w[1].1 - w[0].1 * w[1].0).sum();
            turn > 0
        })
        .collect();
    let text: String = bits.iter().map(|b| if *b { '1' } else { '0' }).collect();
    println!("{text}");
    for byte in bits.chunks_exact(8) {
        print!("{:02X} ", byte.iter().fold(0u8, |x, b| x << 1 | *b as u8));
    }
    println!();
}
