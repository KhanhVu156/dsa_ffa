use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let mut lines = input.lines().map(|l| l.split_whitespace().collect::<Vec<_>>());
    let head = lines.next().unwrap();
    let n: usize = head[0].parse().unwrap();
    let t: i64 = head[1].parse().unwrap();
    let cases: Vec<Vec<&str>> = lines.take(n).collect();
    let passed = |c: usize| cases.iter().filter(|x| x[c] == "1").count() as i64;
    let (old, new) = (passed(2), passed(3));
    let rate = |x: i64| 100.0 * x as f64 / n as f64;
    println!("{:.1} {:.1}", rate(old), rate(new));
    let names = |from: &str, to: &str| {
        let v: Vec<&str> = cases.iter().filter(|x| x[2] == from && x[3] == to).map(|x| x[0]).collect();
        if v.is_empty() { "-".to_string() } else { v.join(" ") }
    };
    println!("BROKEN {}\nFIXED {}", names("1", "0"), names("0", "1"));
    let core_broken = cases.iter().any(|x| x[1..] == ["core", "1", "0"]);
    println!("{}", if !core_broken && 100 * (old - new) <= t * n as i64 { "SHIP" } else { "BLOCK" });
}
