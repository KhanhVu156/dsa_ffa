type DoVat = (u32, u32);

fn can_tren(ds: &[DoVat], mut w_con: u32, gia_tri: u32) -> f64 {
    let mut can = gia_tri as f64;
    for &(w, v) in ds {
        if w > w_con {
            return can + v as f64 * w_con as f64 / w as f64;
        }
        w_con -= w;
        can += v as f64;
    }
    can
}

fn thu(ds: &[DoVat], w_con: u32, gia_tri: u32, tot_nhat: &mut u32, so_nut: &mut u32) {
    *so_nut += 1;
    *tot_nhat = gia_tri.max(*tot_nhat);
    if ds.is_empty() || can_tren(ds, w_con, gia_tri) <= *tot_nhat as f64 {
        return;
    }
    let (w, v) = ds[0];
    if w <= w_con {
        thu(&ds[1..], w_con - w, gia_tri + v, tot_nhat, so_nut);
    }
    thu(&ds[1..], w_con, gia_tri, tot_nhat, so_nut);
}

fn quy_hoach_dong(ds: &[DoVat], suc_chua: usize) -> u32 {
    let mut f = vec![0; suc_chua + 1];
    for &(w, v) in ds {
        for j in (w as usize..=suc_chua).rev() {
            f[j] = f[j].max(f[j - w as usize] + v);
        }
    }
    f[suc_chua]
}

fn main() {
    let mut ds = [(12, 24), (7, 13), (11, 23), (8, 15), (9, 16)];
    ds.sort_by(|a, b| (b.1 * a.0).cmp(&(a.1 * b.0)));
    let (mut tot_nhat, mut so_nut) = (0, 0);
    thu(&ds, 26, 0, &mut tot_nhat, &mut so_nut);
    println!("{} {} {}", tot_nhat, so_nut, quy_hoach_dong(&ds, 26));
}
