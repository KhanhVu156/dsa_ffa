use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let mut it = input.split_whitespace();
    let n: usize = it.next().unwrap().parse().unwrap();
    let mut runs = vec![];
    for _ in 0..n {
        let answer = it.next().unwrap();
        runs.push((answer, it.next().unwrap().parse::<u32>().unwrap()));
    }
    let mut votes: Vec<(&str, usize)> = vec![];
    let mut used = 0;
    for (i, &(answer, tokens)) in runs.iter().enumerate() {
        used += tokens;
        match votes.iter_mut().find(|v| v.0 == answer) {
            Some(v) => v.1 += 1,
            None => votes.push((answer, 1)),
        }
        let mut best = votes[0];
        for v in &votes {
            if v.1 > best.1 {
                best = *v;
            }
        }
        let rival = votes.iter().filter(|v| v.0 != best.0).map(|v| v.1).max().unwrap_or(0);
        let left = n - i - 1;
        if best.1 > rival + left || left == 0 {
            let total: u32 = runs.iter().map(|r| r.1).sum();
            println!("{} {} {used} {}", best.0, i + 1, total - used);
            break;
        }
    }
}
