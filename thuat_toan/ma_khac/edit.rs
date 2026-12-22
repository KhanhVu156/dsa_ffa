fn khoang_cach_chinh_sua(x: &str, y: &str) -> usize {
    let (x, y): (Vec<char>, Vec<char>) = (x.chars().collect(), y.chars().collect());
    let mut f = vec![vec![0; y.len() + 1]; x.len() + 1];
    for i in 0..=x.len() {
        for j in 0..=y.len() {
            f[i][j] = if i == 0 {
                j
            } else if j == 0 {
                i
            } else {
                let thay = f[i - 1][j - 1] + (x[i - 1] != y[j - 1]) as usize;
                thay.min(f[i - 1][j] + 1).min(f[i][j - 1] + 1)
            };
        }
    }
    f[x.len()][y.len()]
}

fn main() {
    println!("{}", khoang_cach_chinh_sua("kitten", "sitting"));
}
