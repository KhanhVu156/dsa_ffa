use std::io::*;

fn main() {
    let text = read_to_string(stdin()).unwrap();
    let mut lines = text.lines();
    let (limit, ratio) = lines.next().unwrap().split_once(' ').unwrap();
    let (limit, ratio): (u64, u64) = (limit.parse().unwrap(), ratio.parse().unwrap());
    let mut total = 0;
    for line in lines.skip(1) {
        let w: Vec<&str> = line.split_whitespace().collect();
        let (path, packed, real): (&str, u64, u64) = (w[0], w[1].parse().unwrap(), w[2].parse().unwrap());
        let word = if path.starts_with('/') || path.split('/').any(|p| p == "..") {
            "BAD PATH"
        } else if real > ratio * packed {
            "BOMB"
        } else if total + real > limit {
            "FULL"
        } else {
            total += real;
            "OK"
        };
        println!("{word} {path}");
    }
    println!("TOTAL {total}");
}
