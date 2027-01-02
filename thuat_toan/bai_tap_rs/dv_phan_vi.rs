use std::cmp::Reverse;
use std::collections::BTreeMap;
use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let mut lines = input.lines();
    let n: usize = lines.next().unwrap().trim().parse().unwrap();
    let mut routes: BTreeMap<&str, (Vec<u64>, u32)> = BTreeMap::new();
    let mut broken = 0;
    for _ in 0..n {
        let line = lines.next().unwrap_or("");
        let p: Vec<&str> = line.split_whitespace().collect();
        let parsed = match p[..] {
            [route, code, ms] => {
                code.parse::<u32>().ok().zip(ms.parse::<u64>().ok()).map(|(c, m)| (route, c, m))
            }
            _ => None,
        };
        let Some((route, code, ms)) = parsed else {
            broken += 1;
            continue;
        };
        let entry = routes.entry(route).or_default();
        entry.0.push(ms);
        entry.1 += u32::from(code >= 500);
    }
    let mut rows = Vec::new();
    for (route, (mut times, errors)) in routes {
        times.sort_unstable();
        rows.push((Reverse(times[(95 * times.len()).div_ceil(100) - 1]), route, times.len(), errors));
    }
    rows.sort();
    for (Reverse(p95), route, count, errors) in rows {
        println!("{route} {count} {errors} {p95}");
    }
    println!("BROKEN {broken}");
}
