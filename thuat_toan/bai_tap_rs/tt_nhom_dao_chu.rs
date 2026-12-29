use std::collections::HashMap;
use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let mut groups: Vec<Vec<&str>> = Vec::new();
    let mut index = HashMap::new();
    for word in input.split_whitespace() {
        let mut key: Vec<u8> = word.bytes().collect();
        key.sort_unstable();
        let i = *index.entry(key).or_insert(groups.len());
        if i == groups.len() {
            groups.push(Vec::new());
        }
        groups[i].push(word);
    }
    for group in groups {
        println!("{}", group.join(" "));
    }
}
