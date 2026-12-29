use std::io;

fn response(tasks: &[(u64, u64)]) -> Option<u64> {
    let (&(cost, period), higher) = tasks.split_last()?;
    let mut r = cost;
    while r <= period {
        let next = cost + higher.iter().map(|&(c, t)| r.div_ceil(t) * c).sum::<u64>();
        if next == r {
            return Some(r);
        }
        r = next;
    }
    None
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let v: Vec<u64> = input.split_whitespace().skip(1).map(|x| x.parse().unwrap()).collect();
    let tasks: Vec<(u64, u64)> = v.chunks_exact(2).map(|p| (p[0], p[1])).collect();
    for i in 1..=tasks.len() {
        match response(&tasks[..i]) {
            Some(r) => println!("{r}"),
            None => println!("MISS"),
        }
    }
}
