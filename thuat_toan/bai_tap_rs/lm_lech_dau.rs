use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let mut lines = input.lines();
    let k: usize = lines.next().unwrap().trim().parse().unwrap();
    let names: Vec<&str> = lines.next().unwrap().split_whitespace().collect();
    let (mut history, mut first, mut total) = (Vec::new(), None, 0);
    for (cycle, line) in lines.skip(1).enumerate() {
        let (got, want) = line.split_once('|').unwrap();
        let got: Vec<&str> = got.split_whitespace().collect();
        let mut bad = Vec::new();
        for ((name, g), w) in names.iter().zip(&got).zip(want.split_whitespace()) {
            if w != "x" && *g != w {
                bad.push(format!("FIRST {cycle} {name} {g} {w}"));
            }
        }
        total += usize::from(!bad.is_empty());
        if first.is_none() && !bad.is_empty() {
            first = Some((cycle, bad));
        }
        history.push(got.join(" "));
    }
    let Some((cycle, bad)) = first else {
        println!("MATCH");
        return;
    };
    for (i, row) in history.iter().enumerate().take(cycle).skip(cycle.saturating_sub(k)) {
        println!("{i} {row}");
    }
    println!("{}\nTOTAL {total}", bad.join("\n"));
}
