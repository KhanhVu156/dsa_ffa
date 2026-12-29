use std::io;

fn join<T: ToString>(a: &[T]) -> String {
    a.iter().map(T::to_string).collect::<Vec<_>>().join(" ")
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let v: Vec<i64> = input.split_whitespace().map(|x| x.parse().unwrap()).collect();
    let n = v[0] as usize;
    let mut a = v[1..=n].to_vec();
    match a.iter().copied().filter(|x| x % 2 != 0).max() {
        Some(x) => println!("{} {x}", a.iter().position(|y| *y == x).unwrap()),
        None => println!("KHONG CO"),
    }
    a.rotate_right(v[n + 1] as usize % n);
    println!("{}", join(&a));
}
