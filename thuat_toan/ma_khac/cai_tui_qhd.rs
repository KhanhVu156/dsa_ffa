fn cai_tui_bang(suc_chua: usize, do_vat: &[(usize, u32)]) -> (u32, Vec<usize>) {
    let n = do_vat.len();
    let mut f = vec![vec![0; suc_chua + 1]; n + 1];
    for i in 1..=n {
        let (w, v) = do_vat[i - 1];
        for j in 0..=suc_chua {
            f[i][j] = f[i - 1][j];
            if w <= j {
                f[i][j] = f[i][j].max(f[i - 1][j - w] + v);
            }
        }
    }
    let (mut chon, mut j) = (vec![], suc_chua);
    for i in (1..=n).rev() {
        if f[i][j] != f[i - 1][j] {
            chon.push(i);
            j -= do_vat[i - 1].0;
        }
    }
    chon.reverse();
    (f[n][suc_chua], chon)
}

fn cai_tui_mot_chieu(suc_chua: usize, do_vat: &[(usize, u32)]) -> u32 {
    let mut f = vec![0; suc_chua + 1];
    for &(w, v) in do_vat {
        for j in (w..=suc_chua).rev() {
            f[j] = f[j].max(f[j - w] + v);
        }
    }
    f[suc_chua]
}

fn main() {
    let do_vat = [(5, 10), (4, 40), (6, 30), (3, 50)];
    let (gia_tri, chon) = cai_tui_bang(10, &do_vat);
    println!("{}\n{:?}\n{}", gia_tri, chon, cai_tui_mot_chieu(10, &do_vat));
}
