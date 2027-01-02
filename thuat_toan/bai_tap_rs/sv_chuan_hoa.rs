use std::collections::*;
use std::io::*;

fn minutes(text: &str) -> i32 {
    text[..2].parse::<i32>().unwrap() * 60 + text[3..5].parse::<i32>().unwrap()
}

fn main() {
    let text = read_to_string(stdin()).unwrap();
    let (mut events, mut bad) = (vec![], 0);
    for line in text.lines().skip(1) {
        let w: Vec<&str> = line.split_whitespace().collect();
        if w.len() == 5 && w[1] == "ssh" {
            let offset = minutes(&w[0][6..]) * if &w[0][5..6] == "+" { 1 } else { -1 };
            events.push((minutes(w[0]) - offset, w[3], w[4], w[2] == "Accepted"));
        } else if line.contains("time=") {
            let f: HashMap<&str, &str> = line.split(';').map(|p| p.split_once('=').unwrap()).collect();
            events.push((minutes(f["time"]), f["user"], f["ip"], f["result"] == "ok"));
        } else {
            bad += 1;
        }
    }
    events.sort_by_key(|e| e.0);
    for (t, user, ip, ok) in events {
        println!("{:02}:{:02} {user} {ip} {}", t / 60, t % 60, if ok { "success" } else { "failure" });
    }
    println!("UNPARSED {bad}");
}
