use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let mut lines =
        input.lines().map(|l| l.split_whitespace().map(|x| x.parse::<f64>().unwrap()).collect::<Vec<_>>());
    let head = lines.next().unwrap();
    let (n, d) = (head[0] as usize, head[1] as usize);
    let rows: Vec<Vec<f64>> = lines.take(3 * n).collect();
    let (q, rest) = rows.split_at(n);
    let (k, v) = rest.split_at(n);
    for i in 0..n {
        let scores: Vec<f64> = (0..=i)
            .map(|j| q[i].iter().zip(&k[j]).map(|(a, b)| a * b).sum::<f64>() / (d as f64).sqrt())
            .collect();
        let top = scores.iter().copied().fold(f64::MIN, f64::max);
        let e: Vec<f64> = scores.iter().map(|s| (s - top).exp()).collect();
        let total: f64 = e.iter().sum();
        let row: Vec<String> = (0..d)
            .map(|c| {
                let x = (0..=i).map(|j| e[j] * v[j][c]).sum::<f64>() / total;
                format!("{:.3}", if x.abs() < 0.0005 { 0.0 } else { x })
            })
            .collect();
        println!("{}", row.join(" "));
    }
}
