use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let n: usize = input.trim().parse().unwrap();
    for i in 1..=n {
        println!("{}{}", " ".repeat(n - i), "*".repeat(2 * i - 1));
    }
    for i in 1..=n {
        print!("{}", " ".repeat(n - i));
        if i == 1 || i == n {
            println!("{}", "*".repeat(2 * i - 1));
        } else {
            println!("*{}*", " ".repeat(2 * i - 3));
        }
    }
}
