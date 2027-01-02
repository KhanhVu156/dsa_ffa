use std::io::*;

fn main() {
    let text = read_to_string(stdin()).unwrap();
    let lines: Vec<Vec<&str>> = text.lines().map(|l| l.split_whitespace().collect()).collect();
    let n: usize = lines[0][0].parse().unwrap();
    let (old, new) = (&lines[1..=n], &lines[n + 2..]);
    let status = |list: &[Vec<&str>], id: &str| list.iter().find(|r| r[0] == id).map(|r| r[1] == "pass");
    let moved = |from: bool| -> Vec<&str> {
        new.iter()
            .map(|r| r[0])
            .filter(|id| status(old, id) == Some(from) && status(new, id) == Some(!from))
            .collect()
    };
    let gone: Vec<&str> = old.iter().map(|r| r[0]).filter(|id| status(new, id).is_none()).collect();
    let (broke, built) = (moved(true), moved(false));
    if !gone.is_empty() {
        println!("REMOVED {}", gone.join(" "));
    } else if !broke.is_empty() {
        println!("BROKE {}", broke.join(" "));
    } else if built.len() > 1 {
        println!("TOO MANY {}", built.join(" "));
    } else {
        match new.iter().find(|r| r[1] == "fail" && (r[2] == "-" || status(new, r[2]) == Some(true))) {
            Some(r) => println!("NEXT {}", r[0]),
            None => println!("DONE"),
        }
    }
}
