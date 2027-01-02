use std::io::*;

fn main() {
    let text = read_to_string(stdin()).unwrap();
    let mut lines = text.lines();
    let need: Vec<(&str, u32)> = lines
        .next()
        .unwrap()
        .split_whitespace()
        .map(|c| c.split_once('=').unwrap())
        .map(|(name, t)| (name, t.parse().unwrap()))
        .collect();
    for (i, line) in lines.skip(1).enumerate() {
        let scores = line.split_whitespace().map(|x| x.parse::<u32>().unwrap());
        let low: Vec<&str> = need.iter().zip(scores).filter(|(c, s)| *s < c.1).map(|(c, _)| c.0).collect();
        if low.is_empty() {
            println!("{} PASS", i + 1);
            return;
        }
        println!("{} FAIL {}", i + 1, low.join(" "));
    }
    println!("ESCALATE TO A PERSON");
}
