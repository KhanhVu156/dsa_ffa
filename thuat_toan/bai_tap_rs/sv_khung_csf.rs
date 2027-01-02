use std::io::*;

fn main() {
    let text = read_to_string(stdin()).unwrap();
    let names = ["govern", "identify", "protect", "detect", "respond", "recover"];
    let (mut have, mut total) = ([0; 6], [0; 6]);
    for line in text.lines().skip(1) {
        let w: Vec<&str> = line.split_whitespace().collect();
        let i = names.iter().position(|n| *n == w[1]).unwrap();
        total[i] += 1;
        have[i] += (w[2] == "yes") as u32;
    }
    for i in 0..6 {
        println!("{} {}/{}", names[i], have[i], total[i]);
    }
    println!("WEAKEST {}", names[(0..6).min_by_key(|&i| have[i]).unwrap()]);
}
