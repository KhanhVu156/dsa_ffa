use std::io;

fn join<T: ToString>(a: &[T]) -> String {
    a.iter().map(T::to_string).collect::<Vec<_>>().join(" ")
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let v: Vec<i64> = input.split_whitespace().map(|x| x.parse().unwrap()).collect();
    let n = v[0];
    let diagonal = |shift: i64| -> Vec<i64> {
        (0..n)
            .filter(|i| (0..n).contains(&(i + shift)))
            .map(|i| v[(1 + i * n + i + shift) as usize])
            .collect()
    };
    // max_by_key keeps the last of equals, so go from right to left.
    let best = (1 - n..n).rev().map(diagonal).max_by_key(|d| d.iter().sum::<i64>()).unwrap();
    println!("{}\n{}", join(&best), best.iter().sum::<i64>());
}
