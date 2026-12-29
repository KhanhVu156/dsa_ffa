use std::io;
use std::thread;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let mut it = input.split_whitespace().map(|x| x.parse::<i64>().unwrap());
    let (_, c) = (it.next(), it.next().unwrap() as usize);
    let v: Vec<i64> = it.collect();
    let sums: Vec<i64> = thread::scope(|s| {
        let threads: Vec<_> = v.chunks(c).map(|part| s.spawn(move || part.iter().sum())).collect();
        threads.into_iter().map(|t| t.join().unwrap()).collect()
    });
    let out: Vec<String> = sums.iter().map(|x| x.to_string()).collect();
    println!("{}\n{}", out.join(" "), sums.iter().sum::<i64>());
}
