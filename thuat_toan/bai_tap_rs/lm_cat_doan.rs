use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let mut it = input.split_whitespace();
    let s: usize = it.next().unwrap().parse().unwrap();
    let o: usize = it.next().unwrap().parse().unwrap();
    let words: Vec<&str> = it.collect();
    let mut start = 0;
    loop {
        let end = (start + s).min(words.len());
        println!("{start}: {}", words[start..end].join(" "));
        if end == words.len() {
            break;
        }
        start += s - o;
    }
}
