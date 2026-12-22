fn minimax(la: &[i32], nhanh: usize, la_max: bool) -> i32 {
    if la.len() == 1 {
        return la[0];
    }
    let gia_tri = la.chunks(la.len() / nhanh).map(|c| minimax(c, nhanh, !la_max));
    if la_max { gia_tri.max().unwrap() } else { gia_tri.min().unwrap() }
}

fn alpha_beta(la: &[(usize, i32)], nhanh: usize, la_max: bool, mut a: i32, mut b: i32, xet: &mut [bool]) -> i32 {
    if let [(i, v)] = la {
        xet[*i] = true;
        return *v;
    }
    let mut tot = if la_max { i32::MIN } else { i32::MAX };
    for con in la.chunks(la.len() / nhanh) {
        let v = alpha_beta(con, nhanh, !la_max, a, b, xet);
        if la_max {
            tot = tot.max(v);
            a = a.max(tot);
        } else {
            tot = tot.min(v);
            b = b.min(tot);
        }
        if b <= a {
            break;
        }
    }
    tot
}

fn main() {
    let la = [3, 12, 8, 2, 4, 6, 14, 5, 2];
    let danh_so: Vec<_> = la.into_iter().enumerate().collect();
    let mut xet = [false; 9];
    let v = alpha_beta(&danh_so, 3, true, i32::MIN, i32::MAX, &mut xet);
    println!("{} {}", minimax(&la, 3, true), v);
    let bo_qua: Vec<_> = (0..9).filter(|&i| !xet[i]).collect();
    println!("{:?}", bo_qua);
}
