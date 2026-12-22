use std::collections::HashMap;

type MoHinh = HashMap<&'static str, Vec<(&'static str, f64)>>;

fn giai_ma_chum(mo_hinh: &MoHinh, bat_dau: &'static str, buoc: usize, k: usize) -> (Vec<&'static str>, f64) {
    let mut chum = vec![(vec![bat_dau], 1.0)];
    for _ in 0..buoc {
        let mut mo_rong = vec![];
        for (cau, diem) in &chum {
            for &(tu, p) in &mo_hinh[cau.last().unwrap()] {
                let mut moi = cau.clone();
                moi.push(tu);
                mo_rong.push((moi, diem * p));
            }
        }
        mo_rong.sort_by(|a, b| b.1.partial_cmp(&a.1).unwrap());
        mo_rong.truncate(k);
        chum = mo_rong;
    }
    chum.swap_remove(0)
}

fn main() {
    let mo_hinh = MoHinh::from([
        ("tôi", vec![("ăn", 0.55), ("đi", 0.45)]),
        ("ăn", vec![("cơm", 0.42), ("sáng", 0.33), ("tối", 0.25)]),
        ("đi", vec![("học", 0.56), ("làm", 0.24), ("chơi", 0.20)]),
    ]);
    for k in [1, 2] {
        let (cau, diem) = giai_ma_chum(&mo_hinh, "tôi", 2, k);
        println!("{} {:.4}", cau.join(" "), diem);
    }
}
