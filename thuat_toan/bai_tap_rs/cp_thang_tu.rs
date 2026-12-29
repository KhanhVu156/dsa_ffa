use std::io;

fn one_apart(a: &str, b: &str) -> bool {
    a.bytes().zip(b.bytes()).filter(|(x, y)| x != y).count() == 1
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let words: Vec<&str> = input.split_whitespace().skip(1).collect();
    let [dictionary @ .., start, goal] = &words[..] else { return };
    let mut left: Vec<&str> = dictionary.iter().copied().filter(|w| w != start).collect();
    let mut layer = vec![*start];
    let mut steps = 0;
    while !layer.is_empty() {
        if layer.contains(goal) {
            return println!("{steps}");
        }
        let (near, far): (Vec<_>, Vec<_>) =
            left.into_iter().partition(|w| layer.iter().any(|x| one_apart(w, x)));
        (layer, left) = (near, far);
        steps += 1;
    }
    println!("-1");
}
