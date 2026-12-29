use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let mut useful = 0;
    for line in input.lines().skip(1).filter(|l| !l.trim().is_empty()) {
        let x: Vec<f64> = line.split_whitespace().map(|v| v.parse().unwrap()).collect();
        let n = x.len() as f64;
        let mean = x.iter().sum::<f64>() / n;
        let std = (x.iter().map(|v| (v - mean).powi(2)).sum::<f64>() / n).sqrt();
        let flat = x.iter().all(|v| *v == x[0]);
        useful += u32::from(!flat);
        let row: Vec<String> = x
            .iter()
            .map(|v| {
                let a = if flat { 0.0 } else { (v - mean) / std };
                format!("{:.3}", if a.abs() < 0.0005 { 0.0 } else { a })
            })
            .collect();
        println!("{}", row.join(" "));
    }
    println!("{useful}");
}
