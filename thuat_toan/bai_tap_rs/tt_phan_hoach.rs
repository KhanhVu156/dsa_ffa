use std::io;

fn join<T: ToString>(a: &[T]) -> String {
    a.iter().map(T::to_string).collect::<Vec<_>>().join(" ")
}

fn write(left: u32, limit: u32, parts: &mut Vec<u32>) {
    if left == 0 {
        return println!("{}", join(parts));
    }
    for x in (1..=left.min(limit)).rev() {
        parts.push(x);
        write(left - x, x - 1, parts);
        parts.pop();
    }
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let n = input.trim().parse().unwrap();
    write(n, n, &mut Vec::new());
}
