fn mo_phong_hang_doi(so_may: usize, yeu_cau: &[(f64, f64)]) -> f64 {
    let mut ranh_luc: Vec<f64> = vec![0.0; so_may];
    let mut tong_cho = 0.0;
    for &(den, xu_ly) in yeu_cau {
        let may = ranh_luc.iter_mut().min_by(|a, b| a.partial_cmp(b).unwrap()).unwrap();
        let bat_dau = may.max(den);
        tong_cho += bat_dau - den;
        *may = bat_dau + xu_ly;
    }
    tong_cho / yeu_cau.len() as f64
}

fn main() {
    let mau = [2.0, 3.0, 1.0, 4.0, 2.5];
    let yeu_cau: Vec<(f64, f64)> = (0..20).map(|i| (i as f64, mau[i % 5])).collect();
    for so_may in [2, 3, 4] {
        print!("{:.2} ", mo_phong_hang_doi(so_may, &yeu_cau));
    }
    println!();
}
