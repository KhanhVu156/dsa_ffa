use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let p: Vec<&str> = input.split_whitespace().collect();
    let number = |i: usize| p[i].parse::<f64>().unwrap();
    let marks = [number(1), number(2), number(3)];
    let area = match p[4] {
        "A" => 2.0,
        "B" => 1.0,
        "C" => 0.5,
        _ => 0.0,
    };
    let group = match p[5] {
        "1" => 2.5,
        "2" => 1.5,
        "3" => 1.0,
        _ => 0.0,
    };
    let sum = marks.iter().sum::<f64>() + area + group;
    let pass = sum >= number(0) - 1e-9 && !marks.contains(&0.0);
    println!("{} {sum:.2}", if pass { "DAU" } else { "ROT" });
}
