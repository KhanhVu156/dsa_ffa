use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let v: Vec<i64> = input.split_whitespace().map(|x| x.parse().unwrap()).collect();
    let mut jobs: Vec<(i64, i64)> = v[1..].chunks_exact(2).map(|p| (p[1], p[0])).collect();
    jobs.sort_unstable(); // by deadline
    let (mut now, mut latest) = (0, 0);
    for (deadline, time) in jobs {
        now += time;
        latest = latest.max(now - deadline);
    }
    println!("{latest}");
}
