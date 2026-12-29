use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let v: Vec<u64> = input.split_whitespace().map(|x| x.parse().unwrap()).collect();
    let (n, d) = (v[0] as usize, &v[1..]);
    let mut cost = vec![vec![0; n + 1]; n + 1];
    for length in 2..=n {
        for i in 1..=n + 1 - length {
            let j = i + length - 1;
            cost[i][j] = (i..j).map(|k| cost[i][k] + cost[k + 1][j] + d[i - 1] * d[k] * d[j]).min().unwrap();
        }
    }
    println!("{}", cost[1][n]);
}
