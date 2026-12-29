use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let v: Vec<i64> = input.split_whitespace().map(|x| x.parse().unwrap()).collect();
    let mut error = 0;
    for group in v[2..].chunks(v[1] as usize) {
        let m = group.iter().map(|x| x.abs()).max().unwrap();
        let q: Vec<i64> =
            group.iter().map(|x| (14 * x.abs() + m).checked_div(2 * m).unwrap_or(0) * x.signum()).collect();
        println!("{}", q.iter().map(i64::to_string).collect::<Vec<_>>().join(" "));
        error += group.iter().zip(&q).map(|(x, k)| (7 * x - k * m).abs()).sum::<i64>();
    }
    println!("{:.2}", error as f64 / 7.0);
}
