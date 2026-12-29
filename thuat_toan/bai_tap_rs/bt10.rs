use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let sum: u32 = input
        .trim()
        .bytes()
        .rev()
        .enumerate()
        .map(|(i, c)| {
            let x = u32::from(c - b'0');
            match (i % 2, 2 * x) {
                (0, _) => x,
                (_, y) if y > 9 => y - 9,
                (_, y) => y,
            }
        })
        .sum();
    println!("{}", if sum.is_multiple_of(10) { "YES" } else { "NO" });
}
