struct SinhVien {
    ma: &'static str,
    ten: &'static str,
    diem: f64,
}

fn truoc(a: &SinhVien, b: &SinhVien) -> bool {
    a.diem > b.diem || (a.diem == b.diem && a.ten < b.ten)
}

fn sap_xep_sinh_vien(ds: &mut [SinhVien]) {
    for i in 1..ds.len() {
        let mut j = i;
        while j > 0 && truoc(&ds[j], &ds[j - 1]) {
            ds.swap(j, j - 1);
            j -= 1;
        }
    }
}

fn main() {
    let mut ds = [
        ("SV1", "An", 8.0),
        ("SV2", "Bình", 9.0),
        ("SV3", "Chi", 8.0),
        ("SV4", "Dũng", 7.5),
        ("SV5", "Anh", 8.0),
    ]
    .map(|(ma, ten, diem)| SinhVien { ma, ten, diem });
    sap_xep_sinh_vien(&mut ds);
    for s in &ds {
        println!("{} {} {:.1}", s.ma, s.ten, s.diem);
    }
}
