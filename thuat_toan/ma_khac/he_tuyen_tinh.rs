fn lap(a: &[Vec<f64>], b: &[f64], gauss_seidel: bool) -> (Vec<f64>, u32) {
    let n = b.len();
    let mut x = vec![0.0; n];
    let mut k = 0;
    loop {
        k += 1;
        let cu = x.clone();
        for i in 0..n {
            let nguon = if gauss_seidel { &x } else { &cu };
            let tong: f64 = (0..n).filter(|&j| j != i).map(|j| a[i][j] * nguon[j]).sum();
            x[i] = (b[i] - tong) / a[i][i];
        }
        let sai_so = x.iter().zip(&cu).map(|(p, q)| (p - q).abs()).fold(0.0, f64::max);
        if sai_so < 1e-6 || k == 500 {
            return (x, k);
        }
    }
}

fn main() {
    let a = [
        vec![10.0, -1.0, 2.0, 0.0],
        vec![-1.0, 11.0, -1.0, 3.0],
        vec![2.0, -1.0, 10.0, -1.0],
        vec![0.0, 3.0, -1.0, 8.0],
    ];
    for gauss_seidel in [false, true] {
        let (x, so_lan) = lap(&a, &[6.0, 25.0, -11.0, 15.0], gauss_seidel);
        println!("{:.4?} {}", x, so_lan);
    }
}
