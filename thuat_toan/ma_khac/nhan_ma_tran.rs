fn ngoac(tach: &[Vec<usize>], i: usize, j: usize) -> String {
    if i == j {
        return format!("A{i}");
    }
    let k = tach[i][j];
    format!("({}×{})", ngoac(tach, i, k), ngoac(tach, k + 1, j))
}

fn nhan_day_ma_tran(p: &[u64]) -> (u64, String) {
    let n = p.len() - 1;
    let mut f = vec![vec![0; n + 1]; n + 1];
    let mut tach = vec![vec![0; n + 1]; n + 1];
    for do_dai in 2..=n {
        for i in 1..=n - do_dai + 1 {
            let j = i + do_dai - 1;
            (f[i][j], tach[i][j]) = (i..j)
                .map(|k| (f[i][k] + f[k + 1][j] + p[i - 1] * p[k] * p[j], k))
                .min()
                .unwrap();
        }
    }
    (f[1][n], ngoac(&tach, 1, n))
}

fn main() {
    let (so_phep_nhan, cach_dat) = nhan_day_ma_tran(&[10, 30, 5, 60]);
    println!("{} {}", so_phep_nhan, cach_dat);
}
