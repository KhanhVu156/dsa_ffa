use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let v: Vec<i64> = input.split_whitespace().map(|x| x.parse().unwrap()).collect();
    let mut jobs: Vec<(i64, i64, i64)> = v[1..].chunks_exact(3).map(|p| (p[1], p[0], p[2])).collect();
    jobs.sort_unstable(); // by finishing time
    let mut best = vec![0];
    for (i, &(_, start, pay)) in jobs.iter().enumerate() {
        let before = jobs[..i].partition_point(|j| j.0 <= start);
        best.push(best[i].max(best[before] + pay));
    }
    println!("{}", best[jobs.len()]);
}
