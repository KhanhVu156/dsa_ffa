use std::io;

fn join<T: ToString>(a: &[T]) -> String {
    a.iter().map(T::to_string).collect::<Vec<_>>().join(" ")
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let n: usize = input.trim().parse().unwrap();
    for i in 0..n {
        let mut row: Vec<usize> = (i * n + 1..=i * n + n).collect();
        if i % 2 == 1 {
            row.reverse();
        }
        println!("{}", join(&row));
    }
}
