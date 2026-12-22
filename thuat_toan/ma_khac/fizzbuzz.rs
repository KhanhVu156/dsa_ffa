fn fizz_buzz(i: u32) -> String {
    match (i % 3, i % 5) {
        (0, 0) => "FizzBuzz".to_string(),
        (0, _) => "Fizz".to_string(),
        (_, 0) => "Buzz".to_string(),
        _ => i.to_string(),
    }
}

fn main() {
    for i in 1..=30 {
        println!("{}", fizz_buzz(i));
    }
}
