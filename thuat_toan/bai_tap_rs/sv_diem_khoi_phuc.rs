use std::io::*;

fn main() {
    let text = read_to_string(stdin()).unwrap();
    let v: Vec<i64> = text.split_whitespace().map(|x| x.parse().unwrap()).collect();
    let (intrusion, wipe, rpo) = (v[0], v[1], v[2]);
    let alive: Vec<i64> =
        v[4..].chunks(2).filter(|c| c[0] > wipe || c[0] + c[1] > wipe).map(|c| c[0]).collect();
    let list: Vec<String> = alive.iter().map(|t| t.to_string()).collect();
    println!("SURVIVE {}", if list.is_empty() { "none".into() } else { list.join(" ") });
    match alive.iter().filter(|t| **t < intrusion).max() {
        Some(best) => {
            let loss = intrusion - best;
            println!("RESTORE {best} LOSS {loss} {}", if loss <= rpo { "WITHIN RPO" } else { "RPO MISSED" });
        }
        None => println!("NO CLEAN COPY"),
    }
}
