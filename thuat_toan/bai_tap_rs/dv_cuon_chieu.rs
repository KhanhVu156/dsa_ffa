use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    for line in input.lines().skip(1).filter(|l| !l.is_empty()) {
        let p: Vec<&str> = line.split_whitespace().collect();
        let n: u32 = p[0].parse().unwrap();
        let surge = match p[1].strip_suffix('%') {
            Some(x) => (n * x.parse::<u32>().unwrap()).div_ceil(100),
            None => p[1].parse().unwrap(),
        };
        let mut down = match p[2].strip_suffix('%') {
            Some(x) => n * x.parse::<u32>().unwrap() / 100,
            None => p[2].parse().unwrap(),
        };
        if surge + down == 0 {
            down = 1;
        }
        println!("{} {}", n + surge, n.saturating_sub(down));
    }
}
