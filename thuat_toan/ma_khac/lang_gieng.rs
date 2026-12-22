struct Mau {
    dai: f64,
    rong: f64,
    nhan: &'static str,
}

fn phan_loai_1nn(dai: f64, rong: f64, du_lieu: &[Mau]) -> (&'static str, f64) {
    let (mut ket_qua, mut kc_nho_nhat) = ("", f64::INFINITY);
    for m in du_lieu {
        let kc = (dai - m.dai).hypot(rong - m.rong);
        if kc < kc_nho_nhat {
            kc_nho_nhat = kc;
            ket_qua = m.nhan;
        }
    }
    (ket_qua, kc_nho_nhat)
}

fn main() {
    let du_lieu = [
        (1.4, 0.2, "Setosa"),
        (1.3, 0.2, "Setosa"),
        (1.5, 0.2, "Setosa"),
        (4.7, 1.4, "Versicolor"),
        (4.5, 1.5, "Versicolor"),
        (4.9, 1.5, "Versicolor"),
        (6.0, 2.5, "Virginica"),
        (5.8, 2.2, "Virginica"),
        (6.3, 1.8, "Virginica"),
    ]
    .map(|(dai, rong, nhan)| Mau { dai, rong, nhan });
    let (nhan, kc) = phan_loai_1nn(4.8, 1.4, &du_lieu);
    println!("{} {:.3}", nhan, kc);
}
