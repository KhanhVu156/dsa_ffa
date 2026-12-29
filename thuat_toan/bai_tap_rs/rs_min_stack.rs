use std::fmt::{Debug, Display};
use std::io;
use std::str::FromStr;

struct MinStack<T> {
    items: Vec<(T, T)>, // (value, smallest so far)
}

impl<T: Ord + Clone> MinStack<T> {
    fn new() -> Self {
        MinStack { items: Vec::new() }
    }

    fn push(&mut self, x: T) {
        let low = match self.min() {
            Some(m) if *m < x => m.clone(),
            _ => x.clone(),
        };
        self.items.push((x, low));
    }

    fn pop(&mut self) -> Option<T> {
        self.items.pop().map(|(x, _)| x)
    }

    fn min(&self) -> Option<&T> {
        self.items.last().map(|(_, low)| low)
    }
}

fn show(x: Option<impl Display>) {
    match x {
        Some(x) => println!("{x}"),
        None => println!("empty"),
    }
}

fn run<T>(commands: &[&str])
where
    T: Ord + Clone + Display + FromStr,
    T::Err: Debug,
{
    let mut stack = MinStack::<T>::new();
    for c in commands {
        match c.split_once(' ') {
            Some((_, x)) => stack.push(x.trim().parse().unwrap()),
            None if c.trim() == "POP" => show(stack.pop()),
            None => show(stack.min()),
        }
    }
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
