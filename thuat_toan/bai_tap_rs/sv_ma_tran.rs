use std::collections::*;
use std::io::*;

fn main() {
    let text = read_to_string(stdin()).unwrap();
    let lines: Vec<Vec<&str>> = text.lines().map(|l| l.split_whitespace().collect()).collect();
    let n: usize = lines[2][0].parse().unwrap();
    let allowed: HashSet<(&str, &str)> = lines[3..3 + n].iter().map(|w| (w[0], w[1])).collect();
    let seen: HashMap<(&str, &str), &str> = lines[4 + n..].iter().map(|w| ((w[0], w[1]), w[2])).collect();
    let mut good = true;
    for role in &lines[0] {
        for action in &lines[1] {
            let word = match (seen.get(&(*role, *action)), allowed.contains(&(*role, *action))) {
                (None, _) => "UNTESTED",
                (Some(&"200"), false) => "HOLE",
                (Some(&"200"), true) | (Some(&("403" | "404")), false) => continue,
                (Some(_), true) => "BROKEN",
                (Some(_), false) => "ERROR",
            };
            good = false;
            println!("{word} {role} {action}");
        }
    }
    if good {
        println!("ALL GOOD");
    }
}
