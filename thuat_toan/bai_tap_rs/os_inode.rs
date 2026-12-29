use std::io;

fn join<T: ToString>(a: &[T]) -> String {
    a.iter().map(T::to_string).collect::<Vec<_>>().join(" ")
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let v: Vec<u64> = input.split_whitespace().map(|x| x.parse().unwrap()).collect();
    let pointers = v[0] / 4;
    let levels = [12, pointers, pointers.pow(2), pointers.pow(3)];
    let level = |x: &u64| {
        let mut block = x / v[0];
        for (i, room) in levels.iter().enumerate() {
            if block < *room {
                return i as i32;
            }
            block -= room;
        }
        -1
    };
    println!("{}", join(&v[1..].iter().map(level).collect::<Vec<_>>()));
}
