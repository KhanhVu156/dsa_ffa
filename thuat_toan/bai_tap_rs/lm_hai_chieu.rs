use std::io::*;

fn main() {
    let text = read_to_string(stdin()).unwrap();
    let lines: Vec<&str> = text.lines().collect();
    let n: usize = lines[0].parse().unwrap();
    let rules = &lines[1..=n];
    let samples = &lines[n + 2..];
    let mut right = 0;
    for line in samples {
        let (want, command) = line.split_once(' ').unwrap();
        match (want, rules.iter().find(|r| command.contains(**r))) {
            ("block", None) => println!("MISSED {command}"),
            ("pass", Some(rule)) => println!("FALSE ALARM {command} BY {rule}"),
            _ => right += 1,
        }
    }
    println!("{right}/{}", samples.len());
}
