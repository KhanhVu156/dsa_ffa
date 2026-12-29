use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let n: u32 = input.trim().parse().unwrap();
    let mut fewest = n;
    for five in 0..=n / 5 {
        for two in 0..=(n - 5 * five) / 2 {
            let notes = five + two + (n - 5 * five - 2 * two);
            if 2 * two > notes {
                fewest = fewest.min(notes);
            }
        }
    }
    println!("{fewest}");
}
