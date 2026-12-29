use std::io;

// before: root, left, right. between: left, root, right. Returns left, right, root.

fn post<'a>(before: &[&'a str], between: &[&'a str]) -> Vec<&'a str> {
    let Some((root, rest)) = before.split_first() else { return Vec::new() };
    let k = between.iter().position(|x| x == root).unwrap();
    [post(&rest[..k], &between[..k]), post(&rest[k..], &between[k + 1..]), vec![root]].concat()
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let words: Vec<&str> = input.split_whitespace().skip(1).collect();
    let (before, between) = words.split_at(words.len() / 2);
    println!("{}", post(before, between).join(" "));
}
