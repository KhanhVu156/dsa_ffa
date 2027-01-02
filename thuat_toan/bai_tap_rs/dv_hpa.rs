use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let v: Vec<i64> = input.split_whitespace().map(|x| x.parse().unwrap()).collect();
    let (target, low, high, window) = (v[0], v[1], v[2], v[3] as usize);
    let mut replicas = low;
    let mut history: Vec<i64> = Vec::new();
    let mut out: Vec<String> = Vec::new();
    for &load in &v[4..] {
        let now = replicas * target;
        let want = if (load - now).abs() * 10 <= now { replicas } else { (load + target - 1) / target };
        history.push(want.clamp(low, high));
        let recent = *history.iter().rev().take(window).max().unwrap();
        replicas = history[history.len() - 1].max(replicas.min(recent));
        out.push(replicas.to_string());
    }
    println!("{}", out.join(" "));
}
