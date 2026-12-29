use std::io;

fn join<T: ToString>(a: &[T]) -> String {
    a.iter().map(T::to_string).collect::<Vec<_>>().join(" ")
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let v: Vec<i64> = input.split_whitespace().map(|x| x.parse().unwrap()).collect();
    let (mut even, mut odd): (Vec<i64>, Vec<i64>) = v[1..].iter().partition(|x| *x % 2 == 0);
    // pop() takes from the end, so sort both the other way round.
    even.sort_unstable_by(|a, b| b.cmp(a));
    odd.sort_unstable();
    let out: Vec<i64> =
        v[1..].iter().map(|x| if x % 2 == 0 { even.pop() } else { odd.pop() }.unwrap()).collect();
    println!("{}", join(&out));
}
