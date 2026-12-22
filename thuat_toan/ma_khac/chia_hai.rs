fn phan_nho_lon_nhat(a: &[usize]) -> usize {
    let nua = a.iter().sum::<usize>() / 2;
    let mut f = vec![false; nua + 1];
    f[0] = true;
    for &v in a {
        for j in (v..=nua).rev() {
            f[j] |= f[j - v];
        }
    }
    f.iter().rposition(|&dat_duoc| dat_duoc).unwrap()
}

fn main() {
    let a = [3, 1, 4, 2, 2, 1];
    let tong: usize = a.iter().sum();
    let p1 = phan_nho_lon_nhat(&a);
    println!("{} {} {}", tong - 2 * p1, p1, tong - p1);
}
