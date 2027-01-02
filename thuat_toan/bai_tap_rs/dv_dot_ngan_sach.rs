use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let v: Vec<u64> = input.split_whitespace().map(|x| x.parse().unwrap()).collect();
    let limit = v[0] * v[1];
    let (long, short) = (v[2] as usize, v[3] as usize);
    let minutes: Vec<&[u64]> = v[5..].chunks(2).collect();
    let burning = |t: usize, window: usize| {
        let part = &minutes[(t + 1).saturating_sub(window)..=t];
        let (asked, failed) = part.iter().fold((0, 0), |s, m| (s.0 + m[0], s.1 + m[1]));
        failed * 1000 > limit * asked
    };
    let mut start = None;
    let mut quiet = true;
    for t in 0..=minutes.len() {
        let on = t < minutes.len() && burning(t, long) && burning(t, short);
        match (start, on) {
            (None, true) => start = Some(t + 1),
            (Some(first), false) => {
                println!("ALERT {first}-{t}");
                quiet = false;
                start = None;
            }
            _ => {}
        }
    }
    if quiet {
        println!("QUIET");
    }
}
