use std::io;

fn settings(clock: u32, f: u32) -> Option<(u32, u32)> {
    if !clock.is_multiple_of(f) {
        return None;
    }
    let ticks = clock / f;
    let divider = (ticks.div_ceil(65536).max(1)..=65536).find(|p| ticks.is_multiple_of(*p))?;
    Some((divider - 1, ticks / divider - 1))
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let v: Vec<u32> = input.split_whitespace().map(|x| x.parse().unwrap()).collect();
    match settings(v[0], v[1]) {
        Some((psc, arr)) => println!("{psc} {arr}"),
        None => println!("NO"),
    }
}
