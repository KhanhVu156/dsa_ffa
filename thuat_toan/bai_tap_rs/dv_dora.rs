use std::io;

fn median(mut v: Vec<i64>) -> String {
    v.sort_unstable();
    let twice = v[(v.len() - 1) / 2] + v[v.len() / 2];
    format!("{}.{} h", twice / 2, twice % 2 * 5)
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let words: Vec<&str> = input.split_whitespace().collect();
    let days: usize = words[0].parse().unwrap();
    let rows: Vec<&[&str]> = words[2..].chunks(4).collect();
    let n = rows.len();
    let hour = |s: &str| s.parse::<i64>().unwrap();
    let lead: Vec<i64> = rows.iter().map(|r| hour(r[1]) - hour(r[0])).collect();
    let recovery: Vec<i64> = rows.iter().filter(|r| r[2] != "-").map(|r| hour(r[2]) - hour(r[1])).collect();
    let failed = recovery.len();
    println!("LEAD {}", median(lead));
    println!("FREQUENCY {}", n * 7 / days);
    println!("RECOVERY {}", if failed == 0 { "none".into() } else { median(recovery) });
    println!("FAIL {}%", 100 * failed / n);
    println!("REWORK {}%", 100 * rows.iter().filter(|r| r[3] == "fix").count() / n);
}
