use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let n: u32 = input.trim().parse().unwrap();
    for i in 1..=n {
        match (i % 3, i % 5) {
            (0, 0) => println!("FizzBuzz"),
            (0, _) => println!("Fizz"),
            (_, 0) => println!("Buzz"),
            _ => println!("{i}"),
        }
    }
}
