use std::io;

fn join<T: ToString>(a: &[T]) -> String {
    a.iter().map(T::to_string).collect::<Vec<_>>().join(" ")
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let v: Vec<usize> = input.split_whitespace().map(|x| x.parse().unwrap()).collect();
    // v[i] is the thread that thread i waits for, 0 for none; n steps are enough to come back.
    let on_cycle = |&i: &usize| {
        let mut path = std::iter::successors(Some(v[i]), |&x| (x != 0 && x != i).then(|| v[x])).take(v[0]);
        path.any(|x| x == i)
    };
    let stuck: Vec<usize> = (1..=v[0]).filter(on_cycle).collect();
    println!("{}", if stuck.is_empty() { "KHONG".into() } else { join(&stuck) });
}
