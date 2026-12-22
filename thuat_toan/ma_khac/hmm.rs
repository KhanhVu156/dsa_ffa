use std::collections::{HashMap, HashSet};

fn main() {
    let kho = [
        "tôi/N ăn/V cơm/N",
        "mẹ/N nấu/V cơm/N",
        "em/N đi/V học/V",
        "tôi/N đọc/V sách/N",
        "bạn/N ăn/V phở/N",
        "mẹ/N đi/V chợ/N",
        "em/N học/V toán/N",
        "tôi/N thích/V đọc/V sách/N",
    ];
    let lam_tron = 1e-3;
    let mut dem_pi: HashMap<&str, f64> = HashMap::new();
    let (mut dem_a, mut dem_b) = (HashMap::new(), HashMap::new());
    let (mut tong_a, mut tong_b) = (HashMap::new(), HashMap::new());
    let (mut cac_tu, mut nhan) = (HashSet::new(), HashSet::new());
    for cau in kho {
        let mut truoc = None;
        for muc in cau.split(' ') {
            let (w, t) = muc.split_once('/').unwrap();
            cac_tu.insert(w);
            nhan.insert(t);
            *dem_b.entry((t, w)).or_insert(0.0) += 1.0;
            *tong_b.entry(t).or_insert(0.0) += 1.0;
            match truoc {
                None => *dem_pi.entry(t).or_insert(0.0) += 1.0,
                Some(s) => {
                    *dem_a.entry((s, t)).or_insert(0.0) += 1.0;
                    *tong_a.entry(s).or_insert(0.0) += 1.0;
                }
            }
            truoc = Some(t);
        }
    }
    let (so_nhan, so_tu) = (nhan.len() as f64, cac_tu.len() as f64);
    let pi = |t| (dem_pi.get(t).unwrap_or(&0.0) + lam_tron) / (kho.len() as f64 + lam_tron * so_nhan);
    let a = |s, t| (dem_a.get(&(s, t)).unwrap_or(&0.0) + lam_tron) / (tong_a[s] + lam_tron * so_nhan);
    let b = |t, w| (dem_b.get(&(t, w)).unwrap_or(&0.0) + lam_tron) / (tong_b[t] + lam_tron * so_tu);
    println!("{:.3} {:.3} {:.3} {:.3}", pi("N"), a("N", "V"), a("V", "N"), b("V", "ăn"));
}
