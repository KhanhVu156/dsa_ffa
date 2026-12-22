use std::collections::HashMap;

type Mau = (f64, f64, &'static str);

fn mien(gia_tri: impl Iterator<Item = f64> + Clone) -> (f64, f64) {
    (gia_tri.clone().fold(f64::INFINITY, f64::min), gia_tri.fold(f64::NEG_INFINITY, f64::max))
}

fn k_lang_gieng(du_lieu: &[Mau], so_bai: f64, so_phut: f64, k: usize) -> (&'static str, Vec<(f64, usize)>) {
    let (b1, b2) = mien(du_lieu.iter().map(|m| m.0));
    let (p1, p2) = mien(du_lieu.iter().map(|m| m.1));
    let mut kc: Vec<(f64, usize)> = du_lieu
        .iter()
        .enumerate()
        .map(|(i, m)| (((m.0 - so_bai) / (b2 - b1)).hypot((m.1 - so_phut) / (p2 - p1)), i))
        .collect();
    kc.sort_by(|a, b| a.partial_cmp(b).unwrap());
    kc.truncate(k);

    let mut phieu: HashMap<&str, usize> = HashMap::new();
    for &(_, i) in &kc {
        *phieu.entry(du_lieu[i].2).or_insert(0) += 1;
    }
    let thang = kc.iter().map(|&(_, i)| du_lieu[i].2).max_by_key(|n| phieu[n]).unwrap();
    (thang, kc)
}

fn main() {
    let du_lieu = [
        (2.0, 300.0, "chưa đạt"),
        (3.0, 450.0, "chưa đạt"),
        (4.0, 600.0, "chưa đạt"),
        (15.0, 1800.0, "đạt"),
        (16.0, 2000.0, "đạt"),
        (18.0, 2400.0, "đạt"),
        (5.0, 2200.0, "chưa đạt"),
        (17.0, 700.0, "đạt"),
    ];
    let (nhan, gan_nhat) = k_lang_gieng(&du_lieu, 14.0, 800.0, 3);
    println!("{}", nhan);
    for (d, i) in gan_nhat {
        println!("{} {:.4}", i + 1, d);
    }
}
