fn doi_tien_tham_lam(menh_gia: &[usize], mut s: usize) -> Option<usize> {
    let mut mg = menh_gia.to_vec();
    mg.sort_by(|a, b| b.cmp(a));
    let mut so_to = 0;
    for m in mg {
        so_to += s / m;
        s %= m;
    }
    (s == 0).then_some(so_to)
}

fn doi_tien_qhd(menh_gia: &[usize], s: usize) -> Option<usize> {
    let mut f = vec![None; s + 1];
    f[0] = Some(0);
    for i in 1..=s {
        f[i] = menh_gia.iter().filter(|&&m| m <= i).filter_map(|&m| f[i - m]).min().map(|t: usize| t + 1);
    }
    f[s]
}

fn main() {
    let nho = [4, 3, 1];
    println!("{} {}", doi_tien_tham_lam(&nho, 6).unwrap(), doi_tien_qhd(&nho, 6).unwrap());
    let vn = [500000, 200000, 100000, 50000, 20000, 10000, 5000, 2000, 1000];
    println!("{}", doi_tien_tham_lam(&vn, 386000).unwrap());
}
