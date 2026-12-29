use std::io;

fn join<T: ToString>(a: &[T]) -> String {
    a.iter().map(T::to_string).collect::<Vec<_>>().join(" ")
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let v: Vec<usize> = input.split_whitespace().map(|x| x.parse().unwrap()).collect();
    let mut frames: Vec<(usize, bool)> = Vec::new(); // (page, used recently)
    let (mut hand, mut faults) = (0, 0);
    for &page in &v[1..] {
        if let Some(frame) = frames.iter_mut().find(|f| f.0 == page) {
            frame.1 = true;
            continue;
        }
        faults += 1;
        if frames.len() < v[0] {
            frames.push((page, true));
            continue;
        }
        while frames[hand].1 {
            frames[hand].1 = false;
            hand = (hand + 1) % v[0];
        }
        frames[hand] = (page, true);
        hand = (hand + 1) % v[0];
    }
    println!("{faults}\n{}", join(&frames.iter().map(|f| f.0).collect::<Vec<_>>()));
}
