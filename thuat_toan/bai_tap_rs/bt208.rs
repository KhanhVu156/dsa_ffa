use std::io;

fn join<T: ToString>(a: &[T]) -> String {
    a.iter().map(T::to_string).collect::<Vec<_>>().join(" ")
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let v: Vec<i64> = input.split_whitespace().map(|x| x.parse().unwrap()).collect();
    let (m, a) = v.split_last().unwrap();
    let mut a = a.to_vec();
    a.rotate_right(*m as usize);
    println!("{}", join(&a));
}
