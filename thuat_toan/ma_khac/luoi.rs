fn duong_di_luoi(mut f: Vec<Vec<u32>>) -> u32 {
    let (m, n) = (f.len(), f[0].len());
    for i in 0..m {
        for j in 0..n {
            f[i][j] += match (i, j) {
                (0, 0) => 0,
                (0, _) => f[i][j - 1],
                (_, 0) => f[i - 1][j],
                _ => f[i - 1][j].min(f[i][j - 1]),
            };
        }
    }
    f[m - 1][n - 1]
}

fn main() {
    let c = vec![vec![1, 3, 1, 2], vec![1, 5, 1, 3], vec![4, 2, 1, 1], vec![2, 1, 4, 1]];
    println!("{}", duong_di_luoi(c));
}
