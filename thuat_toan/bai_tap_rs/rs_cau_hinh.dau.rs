use std::{fmt, io};

enum ConfigError {
    MissingEquals,
    EmptyKey,
    BadNumber,
}

impl fmt::Display for ConfigError {
    fn fmt(&self, f: &mut fmt::Formatter) -> fmt::Result {
        todo!()
    }
}

fn parse_line(line: &str) -> Result<i32, ConfigError> {
    todo!()
}

// On error: the line number (from 1) and the reason.
fn sum(lines: &[&str]) -> Result<i64, (usize, ConfigError)> {
    todo!()
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let lines: Vec<&str> = input.split_whitespace().skip(1).collect();
    match sum(&lines) {
        Ok(total) => println!("sum {total}"),
        Err((line, e)) => println!("line {line}: {e}"),
    }
}
