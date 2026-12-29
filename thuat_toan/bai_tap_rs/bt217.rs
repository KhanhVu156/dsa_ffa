use std::io;

fn join<T: ToString>(a: &[T]) -> String {
    a.iter().map(T::to_string).collect::<Vec<_>>().join(" ")
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let mut a: Vec<i64> = input.split_whitespace().map(|x| x.parse().unwrap()).collect();
    let k = a.pop().unwrap();
    let mut i = 0;
    while i + 1 < a.len() {
        if a[i] == k {
            a.swap(i, i + 1);
            i += 1;
        }
        i += 1;
    }
    println!("{}", join(&a));
}
