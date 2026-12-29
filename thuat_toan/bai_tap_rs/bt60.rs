use std::io;

fn join<T: ToString>(a: &[T]) -> String {
    a.iter().map(T::to_string).collect::<Vec<_>>().join(" ")
}

fn shuffle(a: &[i64]) -> Vec<i64> {
    let (left, right) = a.split_at(a.len() / 2);
    left.iter().zip(right).flat_map(|(x, y)| [*x, *y]).collect()
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let v: Vec<i64> = input.split_whitespace().map(|x| x.parse().unwrap()).collect();
    let a = &v[1..];
    let mut b = shuffle(a);
    println!("{}", join(&b));
    let mut times = 1;
    while b != a {
        b = shuffle(&b);
        times += 1;
    }
    println!("{times}");
}
