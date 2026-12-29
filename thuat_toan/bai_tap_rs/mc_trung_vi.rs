use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let v: Vec<u32> = input.split_whitespace().map(|x| x.parse().unwrap()).collect();
    let k = v[0] as usize;
    for w in v[2..].windows(k) {
        let mut sorted = w.to_vec();
        sorted.sort_unstable();
        println!("{} {}", sorted[k / 2], w.iter().sum::<u32>() / v[0]);
    }
}
