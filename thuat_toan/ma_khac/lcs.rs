fn lcs(x: &str, y: &str) -> String {
    let (x, y): (Vec<char>, Vec<char>) = (x.chars().collect(), y.chars().collect());
    let mut f = vec![vec![0; y.len() + 1]; x.len() + 1];
    for i in 1..=x.len() {
        for j in 1..=y.len() {
            f[i][j] = if x[i - 1] == y[j - 1] {
                f[i - 1][j - 1] + 1
            } else {
                f[i - 1][j].max(f[i][j - 1])
            };
        }
    }
    let (mut kq, mut i, mut j) = (vec![], x.len(), y.len());
    while i > 0 && j > 0 {
        if x[i - 1] == y[j - 1] {
            kq.push(x[i - 1]);
            i -= 1;
            j -= 1;
        } else if f[i - 1][j] >= f[i][j - 1] {
            i -= 1;
        } else {
            j -= 1;
        }
    }
    kq.iter().rev().collect()
}

fn main() {
    println!("{}", lcs("ABCBDAB", "BDCABA").len());
}
