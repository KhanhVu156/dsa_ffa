use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let steps: Vec<i32> = input
        .split_whitespace()
        .map(|s| match s {
            "00" => 0,
            "01" => 1,
            "11" => 2,
            _ => 3,
        })
        .collect();
    let (mut position, mut errors) = (0, 0);
    for w in steps.windows(2) {
        match (w[1] - w[0]).rem_euclid(4) {
            1 => position += 1,
            3 => position -= 1,
            2 => errors += 1,
            _ => {}
        }
    }
    println!("{position} {errors}");
}
