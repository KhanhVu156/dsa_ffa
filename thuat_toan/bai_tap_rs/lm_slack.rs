use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let mut lines = input.lines();
    let c: Vec<i64> = lines.next().unwrap().split_whitespace().map(|x| x.parse().unwrap()).collect();
    let budget = c[0] - c[1] - c[2] - c[3];
    let mut bad = Vec::new();
    for line in lines.skip(1) {
        let (name, cells) = line.split_once(' ').unwrap();
        let (mut sum, mut largest, mut at) = (0, i64::MIN, 0);
        for (i, d) in cells.split_whitespace().map(|x| x.parse::<i64>().unwrap()).enumerate() {
            sum += d;
            if d > largest {
                (largest, at) = (d, i + 1);
            }
        }
        if sum > budget {
            bad.push((budget - sum, name, at));
        }
    }
    bad.sort_by_key(|b| b.0);
    println!("{} {} {}", bad.first().map_or(0, |b| b.0), bad.iter().map(|b| b.0).sum::<i64>(), bad.len());
    for (slack, name, at) in bad {
        println!("{name} {slack} {at}");
    }
}
