use std::fmt::{Debug, Display};
use std::io;
use std::str::FromStr;

struct MinStack<T> {
    items: Vec<T>,
}

impl<T: Ord + Clone> MinStack<T> {
    fn new() -> Self {
        MinStack { items: Vec::new() }
    }

    fn push(&mut self, x: T) {
        todo!()
    }

    fn pop(&mut self) -> Option<T> {
        todo!()
    }

    fn min(&self) -> Option<&T> {
        todo!()
    }
}

fn run<T>(commands: &[&str])
where
    T: Ord + Clone + Display + FromStr,
    T::Err: Debug,
{
    let mut stack = MinStack::<T>::new();
    // Read the commands: x.parse() works for every T: FromStr.
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let lines: Vec<&str> = input.lines().collect();
    if lines[0].starts_with("int") {
        run::<i64>(&lines[1..]);
    } else {
        run::<String>(&lines[1..]);
    }
}
