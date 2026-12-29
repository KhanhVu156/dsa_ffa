use std::collections::HashMap;
use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let mut lines = input.lines();
    let head: Vec<u32> = lines.next().unwrap().split_whitespace().map(|x| x.parse().unwrap()).collect();
    let (mut seen, mut total) = (HashMap::new(), 0);
    for (step, line) in (1..).zip(lines) {
        let (what, tokens) = line.trim().rsplit_once(' ').unwrap();
        total += tokens.parse::<u32>().unwrap();
        let times = seen.entry(what).or_insert(0);
        *times += 1;
        let why = if what.starts_with("finish ") {
            "DONE"
        } else if total > head[1] {
            "BUDGET"
        } else if *times == 3 {
            "LOOP"
        } else if step == head[0] {
            "STEPS"
        } else {
            continue;
        };
        println!("{why} {step} {total}");
        break;
    }
}
