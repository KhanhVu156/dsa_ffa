use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let v: Vec<u64> = input.split_whitespace().map(|x| x.parse().unwrap()).collect();
    let step = ((v[1] << 32) + v[0] / 2) / v[0];
    let mut phase = 0u32;
    println!("{step}");
    for _ in 0..v[2] {
        print!("{} ", phase >> 24);
        phase = phase.wrapping_add(step as u32); // overflow is one full turn
    }
    println!();
}
