use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let v: Vec<i64> = input.split_whitespace().map(|x| x.parse().unwrap()).collect();
    let (mut here, mut best) = (v[1], v[1]);
    for &x in &v[2..] {
        here = x.max(here + x);
        best = best.max(here);
    }
    println!("{best}");
}
