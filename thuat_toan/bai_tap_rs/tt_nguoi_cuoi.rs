use std::io;

fn join<T: ToString>(a: &[T]) -> String {
    a.iter().map(T::to_string).collect::<Vec<_>>().join(" ")
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let v: Vec<usize> = input.split_whitespace().map(|x| x.parse().unwrap()).collect();
    let mut people: Vec<usize> = (1..=v[0]).collect();
    let (mut at, mut out) = (0, Vec::new());
    while !people.is_empty() {
        at = (at + v[1] - 1) % people.len();
        out.push(people.remove(at));
    }
    println!("{}", join(&out));
}
