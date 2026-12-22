fn dtw(a: &[i32], b: &[i32]) -> (i32, Vec<(usize, usize)>) {
    let (n, m) = (a.len(), b.len());
    let mut t = vec![vec![i32::MAX / 2; m + 1]; n + 1];
    t[0][0] = 0;
    for i in 1..=n {
        for j in 1..=m {
            let nho = t[i - 1][j].min(t[i - 1][j - 1]).min(t[i][j - 1]);
            t[i][j] = (a[i - 1] - b[j - 1]).abs() + nho;
        }
    }
    let (mut i, mut j) = (n, m);
    let mut duong = vec![(n - 1, m - 1)];
    while (i, j) != (1, 1) {
        let (cheo, tren, trai) = (t[i - 1][j - 1], t[i - 1][j], t[i][j - 1]);
        if i == 1 {
            j -= 1;
        } else if j == 1 {
            i -= 1;
        } else if cheo <= tren && cheo <= trai {
            i -= 1;
            j -= 1;
        } else if tren < trai {
            i -= 1;
        } else {
            j -= 1;
        }
        duong.push((i - 1, j - 1));
    }
    duong.reverse();
    (t[n][m], duong)
}

fn main() {
    let (khoang_cach, duong) = dtw(&[1, 2, 3, 5, 5, 5, 6], &[1, 1, 2, 2, 3, 5]);
    println!("{}", khoang_cach);
    for (i, j) in duong {
        println!("{} {}", i, j);
    }
}
