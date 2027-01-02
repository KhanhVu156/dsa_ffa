use std::io;

fn amount(s: &str) -> Option<i64> {
    if s == "-" {
        None
    } else if let Some(x) = s.strip_suffix("Mi").or(s.strip_suffix('m')) {
        x.parse().ok()
    } else if let Some(x) = s.strip_suffix("Gi") {
        x.parse::<i64>().ok().map(|v| v * 1024)
    } else {
        s.parse::<f64>().ok().map(|v| (v * 1000.0).round() as i64)
    }
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let mut words = input.split_whitespace().skip(1);
    let mut classes: [Vec<&str>; 3] = Default::default();
    while let Some(name) = words.next() {
        let count: usize = words.next().unwrap().parse().unwrap();
        let v: Vec<Option<i64>> = words.by_ref().take(count * 4).map(amount).collect();
        let strict = v.chunks(2).all(|c| c[1].is_some() && (c[0].is_none() || c[0] == c[1]));
        let class = if v.iter().all(Option::is_none) { 0 } else { 1 + usize::from(strict) };
        classes[class].push(name);
    }
    for (names, class) in classes.iter().zip(["BestEffort", "Burstable", "Guaranteed"]) {
        for name in names {
            println!("{name} {class}");
        }
    }
}
