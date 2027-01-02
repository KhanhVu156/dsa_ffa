use std::collections::*;
use std::io::*;

fn main() {
    let text = read_to_string(stdin()).unwrap();
    let mut lines = text.lines();
    let head: Vec<&str> = lines.next().unwrap().split_whitespace().collect();
    let (span, steps): (i64, &[&str]) = (head[0].parse().unwrap(), &head[1..]);
    let (mut start, mut done) = (HashMap::new(), HashSet::new());
    for line in lines.skip(1) {
        let w: Vec<&str> = line.split_whitespace().collect();
        let (t, user): (i64, &str) = (w[0].parse().unwrap(), w[1]);
        let Some(i) = steps.iter().position(|s| *s == w[2]) else { continue };
        let begin = if i == 0 { Some(t) } else { start.get(&(user, i - 1)).copied() };
        let Some(begin) = begin else { continue };
        start.insert((user, i), begin);
        if i == steps.len() - 1 && t - begin <= span && done.insert(user) {
            println!("{user} {begin} {t}");
        }
    }
    if done.is_empty() {
        println!("NONE");
    }
}
