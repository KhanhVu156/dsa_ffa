use std::fmt::Write;
use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let mut it = input.split_whitespace().map(|x| x.parse::<i64>().unwrap());
    let (n, _) = (it.next().unwrap() as usize, it.next());
    let mut v: Vec<i64> = it.by_ref().take(n).collect();
    v.sort_unstable();
    let mut out = String::new();
    for x in it {
        let smaller = v.partition_point(|&y| y < x);
        let up_to = v.partition_point(|&y| y <= x);
        writeln!(out, "{smaller} {}", up_to - smaller).unwrap();
    }
    print!("{out}");
}
