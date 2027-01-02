use std::io::*;

fn main() {
    let text = read_to_string(stdin()).unwrap();
    let mut lines = text.lines();
    let n: usize = lines.next().unwrap().parse().unwrap();
    let rules: Vec<(&str, usize)> = lines
        .by_ref()
        .take(n)
        .map(|l| l.split_once(' ').unwrap())
        .map(|(p, s)| (p, s.parse().unwrap()))
        .collect();
    let (mut number, mut found) = (0, false);
    for line in lines.skip(1).filter(|l| !l.starts_with('-')) {
        number += 1;
        let Some(added) = line.strip_prefix('+') else { continue };
        for word in added.split_whitespace() {
            let hit =
                rules.iter().find(|(p, size)| word.strip_prefix(p).is_some_and(|rest| rest.len() >= *size));
            if let Some((prefix, _)) = hit {
                found = true;
                println!("{number} {prefix}...{}", &word[word.len() - 4..]);
            }
        }
    }
    println!("{}", if found { "PUSH BLOCKED" } else { "PUSH OK" });
}
