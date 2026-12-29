use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let v: Vec<i64> = input.split_whitespace().map(|x| x.parse().unwrap()).collect();
    let mut events: Vec<(i64, i32)> = v[1..].chunks_exact(2).flat_map(|p| [(p[0], 1), (p[1], -1)]).collect();
    events.sort_unstable(); // at equal times -1 comes first, so the room is free again
    let (mut now, mut most) = (0, 0);
    for (_, change) in events {
        now += change;
        most = most.max(now);
    }
    println!("{most}");
}
