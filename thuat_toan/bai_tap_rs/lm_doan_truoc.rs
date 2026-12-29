use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let mut lines = input.lines();
    let k: usize = lines.next().unwrap().trim().parse().unwrap();
    let mut target: Vec<&str> = lines.next().unwrap().split_whitespace().collect();
    let mut guess: Vec<&str> = lines.next().unwrap().split_whitespace().collect();
    let (mut passes, mut accepted, mut guessed) = (0, 0, 0);
    while !target.is_empty() {
        let g = k.min(target.len());
        let ok = target.iter().zip(&guess).take(g).take_while(|(a, b)| a == b).count();
        let step = (ok + 1).min(target.len());
        println!("{}", target[..step].join(" "));
        target.drain(..step);
        guess.drain(..step);
        passes += 1;
        accepted += ok;
        guessed += g;
    }
    println!("{passes} {accepted}/{guessed}");
}
