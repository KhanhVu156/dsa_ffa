use std::{fmt, io};

enum ConfigError {
    MissingEquals,
    EmptyKey,
    BadNumber,
}

impl fmt::Display for ConfigError {
    fn fmt(&self, f: &mut fmt::Formatter) -> fmt::Result {
        f.write_str(match self {
            ConfigError::MissingEquals => "missing =",
            ConfigError::EmptyKey => "empty key",
            ConfigError::BadNumber => "bad number",
        })
    }
}

fn parse_line(line: &str) -> Result<i32, ConfigError> {
    let (key, value) = line.split_once('=').ok_or(ConfigError::MissingEquals)?;
    if key.is_empty() {
        return Err(ConfigError::EmptyKey);
    }
    value.parse().map_err(|_| ConfigError::BadNumber)
}

fn sum(lines: &[&str]) -> Result<i64, (usize, ConfigError)> {
    let mut total = 0;
    for (i, line) in lines.iter().enumerate() {
        total += i64::from(parse_line(line).map_err(|e| (i + 1, e))?);
    }
    Ok(total)
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let lines: Vec<&str> = input.split_whitespace().skip(1).collect();
    match sum(&lines) {
        Ok(total) => println!("sum {total}"),
        Err((line, e)) => println!("line {line}: {e}"),
    }
}
