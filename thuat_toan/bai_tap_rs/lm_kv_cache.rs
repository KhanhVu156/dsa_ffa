use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let v: Vec<u64> = input.split_whitespace().map(|x| x.parse().unwrap()).collect();
    let per_token = 2 * v[..4].iter().product::<u64>();
    let pages = v[6].div_ceil(v[5]);
    println!("{per_token} {pages} {}", (v[4] << 30) / (v[5] * per_token) / pages);
}
