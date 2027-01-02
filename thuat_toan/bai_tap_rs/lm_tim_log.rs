use std::collections::*;
use std::io::*;

fn main() {
    let text = read_to_string(stdin()).unwrap();
    let mut it = text.lines();
    let head: Vec<&str> = it.next().unwrap().split_whitespace().collect();
    let (word, c, k): (&str, usize, usize) = (head[0], head[1].parse().unwrap(), head[2].parse().unwrap());
    let lines: Vec<&str> = it.skip(1).collect();
    let hits: Vec<usize> = (0..lines.len()).filter(|&i| lines[i].contains(word)).collect();
    println!("{} hits", hits.len());
    let show: BTreeSet<usize> =
        hits.iter().take(k).flat_map(|&i| i.saturating_sub(c)..(i + c + 1).min(lines.len())).collect();
    let mut before = None;
    for j in show {
        if before.is_some_and(|b| j > b + 1) {
            println!("--");
        }
        println!("{}: {}", j + 1, lines[j]);
        before = Some(j);
    }
    if hits.len() > k {
        println!("MORE {}", hits.len() - k);
    }
}
