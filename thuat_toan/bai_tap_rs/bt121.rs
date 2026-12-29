use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let mut lines = input.split('\n');
    let mut s = lines.next().unwrap().to_string();
    let v: Vec<usize> = lines.take(2).map(|x| x.trim().parse().unwrap()).collect();
    s.drain(v[0].min(s.len())..(v[0] + v[1]).min(s.len()));
    println!("{s}");
}
