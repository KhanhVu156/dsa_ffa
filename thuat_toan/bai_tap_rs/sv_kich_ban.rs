use std::collections::*;
use std::io::*;

fn main() {
    let text = read_to_string(stdin()).unwrap();
    let mut lines = text.lines();
    let rule: Vec<i64> = lines.next().unwrap().split_whitespace().map(|x| x.parse().unwrap()).collect();
    let never: HashSet<&str> = lines.next().unwrap().split_whitespace().collect();
    let (mut seen, mut until, mut blocks) = (HashSet::new(), HashMap::new(), vec![]);
    for line in lines.skip(1) {
        let w: Vec<&str> = line.split_whitespace().collect();
        let (t, ip): (i64, &str) = (w[0].parse().unwrap(), w[2]);
        let out = if !seen.insert(w[1]) {
            "DUPLICATE".to_string()
        } else if w[3].parse::<i64>().unwrap() < rule[0] {
            "IGNORE".to_string()
        } else if never.contains(ip) {
            "ASK protected".to_string()
        } else if until.get(ip).is_some_and(|end| t < *end) {
            "ALREADY BLOCKED".to_string()
        } else if blocks.iter().filter(|b| **b > t - rule[2]).count() as i64 >= rule[1] {
            "ASK rate".to_string()
        } else {
            until.insert(ip, t + rule[3]);
            blocks.push(t);
            format!("BLOCK UNTIL {}", t + rule[3])
        };
        println!("{} {out}", w[1]);
    }
    println!("{}", blocks.len());
}
