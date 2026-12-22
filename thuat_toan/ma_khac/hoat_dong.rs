fn chon_hoat_dong(hd: &[(u32, u32)]) -> Vec<(u32, u32)> {
    let mut hd = hd.to_vec();
    hd.sort_by_key(|h| h.1);
    let (mut chon, mut ranh_tu) = (vec![], 0);
    for (bat_dau, ket_thuc) in hd {
        if bat_dau >= ranh_tu {
            chon.push((bat_dau, ket_thuc));
            ranh_tu = ket_thuc;
        }
    }
    chon
}

fn main() {
    let hd = [
        (1, 4), (3, 5), (0, 6), (5, 7), (3, 9), (5, 9),
        (6, 10), (8, 11), (8, 12), (2, 14), (12, 16),
    ];
    for (bat_dau, ket_thuc) in chon_hoat_dong(&hd) {
        println!("{} {}", bat_dau, ket_thuc);
    }
}
