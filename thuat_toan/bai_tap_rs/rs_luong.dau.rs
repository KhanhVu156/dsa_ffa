use std::io;
use std::thread;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let mut it = input.split_whitespace().map(|x| x.parse::<i64>().unwrap());
    let (_, c) = (it.next(), it.next().unwrap() as usize);
    let v: Vec<i64> = it.collect();
    let threads: Vec<_> = v.chunks(c).map(|part| thread::spawn(move || part.iter().sum::<i64>())).collect();
    let sums: Vec<i64> = threads.into_iter().map(|t| t.join().unwrap()).collect();
    let out: Vec<String> = sums.iter().map(|x| x.to_string()).collect();
    println!("{}\n{}", out.join(" "), sums.iter().sum::<i64>());
}
