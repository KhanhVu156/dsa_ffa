use std::io;

fn join<T: ToString>(a: &[T]) -> String {
    a.iter().map(T::to_string).collect::<Vec<_>>().join(" ")
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let v: Vec<u64> = input.split_whitespace().map(|x| x.parse().unwrap()).collect();
    let (slices, times) = v[2..].split_at(v[0] as usize);
    let level = |t: &u64| {
        let mut used = (t - 1) % v[1]; // everything returns to the top after S
        let mut level = 0;
        while level + 1 < slices.len() && used >= slices[level] {
            used -= slices[level];
            level += 1;
        }
        level
    };
    println!("{}", join(&times.iter().map(level).collect::<Vec<_>>()));
}
