use std::io::*;

fn main() {
    let text = read_to_string(stdin()).unwrap();
    let mut lines = text.lines();
    let n: usize = lines.next().unwrap().parse().unwrap();
    let mut real: Vec<(&str, i64)> = lines
        .by_ref()
        .take(n)
        .map(|l| l.split_once(' ').unwrap())
        .map(|(a, b)| (a, b.parse().unwrap()))
        .collect();
    let (mut draft, mut reason, mut open) = (real.clone(), "", false);
    for line in lines.skip(1) {
        let w: Vec<&str> = line.split_whitespace().collect();
        match w[0] {
            "begin" => (draft, reason, open) = (real.clone(), "", true),
            "commit" => {
                open = false;
                if reason.is_empty() {
                    real = draft.clone();
                    println!("COMMITTED");
                } else {
                    println!("ROLLED BACK {reason}");
                }
            }
            _ if !reason.is_empty() => {}
            "fail" => reason = "fault",
            _ => {
                let account = draft.iter_mut().find(|a| a.0 == w[1]).unwrap();
                account.1 += w[2].parse::<i64>().unwrap();
                if account.1 < 0 {
                    reason = "overdraft";
                }
            }
        }
    }
    if open {
        println!("ROLLED BACK {}", if reason.is_empty() { "unfinished" } else { reason });
    }
    for (name, amount) in real {
        println!("{name} {amount}");
    }
}
