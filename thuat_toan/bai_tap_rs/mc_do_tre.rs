use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let v: Vec<u32> = input.split_whitespace().map(|x| x.parse().unwrap()).collect();
    let (n, limit) = (v[0] as usize, u64::from(v[1]) * u64::from(v[2]));
    // wrapping_sub stays correct when the counter rolls over.
    let mut t: Vec<u32> = v[3..].chunks_exact(2).map(|p| p[1].wrapping_sub(p[0])).collect();
    t.sort_unstable();
    let late = t.iter().filter(|x| u64::from(**x) > limit).count();
    let p90 = t[(9 * n).div_ceil(10) - 1];
    println!("{} {} {} {p90} {late}", t[0], t[n - 1], t[n - 1] - t[0]);
}
