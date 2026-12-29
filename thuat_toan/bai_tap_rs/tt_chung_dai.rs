use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let words: Vec<&[u8]> = input.split_whitespace().map(str::as_bytes).collect();
    let mut above = vec![0; words[1].len() + 1];
    for a in words[0] {
        let mut row = vec![0];
        for (j, b) in words[1].iter().enumerate() {
            row.push(if a == b { above[j] + 1 } else { above[j + 1].max(row[j]) });
        }
        above = row;
    }
    println!("{}", above[words[1].len()]);
}
