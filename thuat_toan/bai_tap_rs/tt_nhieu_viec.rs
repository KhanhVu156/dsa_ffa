use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let v: Vec<i64> = input.split_whitespace().map(|x| x.parse().unwrap()).collect();
    let mut jobs: Vec<(i64, i64)> = v[1..].chunks_exact(2).map(|p| (p[1], p[0])).collect();
    jobs.sort_unstable(); // by finishing time
    let (mut free, mut count) = (i64::MIN, 0);
    for (finish, start) in jobs {
        if start >= free {
            free = finish;
            count += 1;
        }
    }
    println!("{count}");
}
