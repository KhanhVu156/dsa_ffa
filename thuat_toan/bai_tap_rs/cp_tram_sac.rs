use std::io;

fn best_line(a: &[u64]) -> u64 {
    let (_, best) = a.iter().fold((0, 0), |(before, now), x| (now, now.max(before + x)));
    best
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let a: Vec<u64> = input.split_whitespace().skip(1).map(|x| x.parse().unwrap()).collect();
    let best = match a.len() {
        1 => a[0],
        n => best_line(&a[1..]).max(best_line(&a[..n - 1])),
    };
    println!("{best}");
}
