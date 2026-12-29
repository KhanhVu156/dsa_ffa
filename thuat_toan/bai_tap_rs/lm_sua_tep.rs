use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let mut lines = input.lines();
    let head: Vec<usize> = lines.next().unwrap().split_whitespace().map(|x| x.parse().unwrap()).collect();
    let mut text = lines.by_ref().take(head[0]).collect::<Vec<_>>().join("\n");
    for line in lines.take(head[1]) {
        let (old, new) = line.split_once(" =>").unwrap();
        let count = text.matches(old).count();
        if count == 1 {
            text = text.replacen(old, new.strip_prefix(' ').unwrap_or(new), 1);
            println!("OK");
        } else {
            println!("ERROR {count} matches");
        }
    }
    println!("---\n{text}");
}
