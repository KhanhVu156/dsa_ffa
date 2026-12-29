use std::io;

fn join<T: ToString>(a: &[T]) -> String {
    a.iter().map(T::to_string).collect::<Vec<_>>().join(" ")
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let v: Vec<i64> = input.split_whitespace().map(|x| x.parse().unwrap()).collect();
    let a = &v[1..];
    let mut best: Vec<(i64, Option<usize>)> = Vec::new(); // (sum, previous index)
    for (i, &x) in a.iter().enumerate() {
        let mut here = (x, None);
        for j in 0..i {
            if a[j] < x && best[j].0 + x > here.0 {
                here = (best[j].0 + x, Some(j));
            }
        }
        best.push(here);
    }
    let mut at = (0..a.len()).rev().max_by_key(|&i| best[i].0);
    println!("{}", best[at.unwrap()].0);
    let mut out = Vec::new();
    while let Some(i) = at {
        out.push(a[i]);
        at = best[i].1;
    }
    out.reverse();
    println!("{}", join(&out));
}
