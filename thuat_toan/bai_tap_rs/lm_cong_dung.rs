use std::io::*;

fn main() {
    let text = read_to_string(stdin()).unwrap();
    let lines: Vec<&str> = text.lines().collect();
    let allowed: Vec<&str> = lines[0].split_whitespace().collect();
    let budget: u32 = lines[1].parse().unwrap();
    let mut checks: Vec<(&str, bool)> = lines[2]
        .split_whitespace()
        .map(|c| c.split_once('=').unwrap())
        .map(|(name, s)| (name, s == "ok"))
        .collect();
    let mut spent = 0;
    for line in &lines[4..] {
        let w: Vec<&str> = line.split_whitespace().collect();
        spent += w[w.len() - 1].parse::<u32>().unwrap();
        if spent > budget {
            println!("OVER BUDGET");
            return;
        }
        if !allowed.contains(&w[0]) {
            println!("BLOCKED {}", w[0]);
        } else if w[0] == "finish" {
            let red: Vec<&str> = checks.iter().filter(|c| !c.1).map(|c| c.0).collect();
            if red.is_empty() {
                println!("ACCEPTED {spent}");
                return;
            }
            println!("SENT BACK {}", red.join(" "));
        } else if let Some(c) = checks.iter_mut().find(|c| c.0 == w[1]) {
            c.1 = w[0] == "fix";
        }
    }
    println!("UNFINISHED");
}
