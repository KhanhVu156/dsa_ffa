use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let mut lines =
        input.lines().map(|l| l.split_whitespace().map(|x| x.parse::<u32>().unwrap()).collect::<Vec<_>>());
    let head = lines.next().unwrap();
    let n = head[0] as usize;
    let (mut ttft, mut tpot) = (vec![], vec![]);
    for t in lines.take(n) {
        ttft.push(t[1] - t[0]);
        let gaps = t.len() - 2;
        tpot.push(if gaps > 0 { (t[t.len() - 1] - t[1]) as f64 / gaps as f64 } else { 0.0 });
    }
    ttft.sort();
    tpot.sort_by(f64::total_cmp);
    let at = |p: usize| (p * n).div_ceil(100) - 1;
    println!("{} {}", ttft[at(50)], ttft[at(95)]);
    println!("{:.1} {:.1}", tpot[at(50)], tpot[at(95)]);
    println!("{}/{n}", ttft.iter().filter(|x| **x <= head[1]).count());
}
