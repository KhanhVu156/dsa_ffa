const HANG: [[usize; 3]; 8] =
    [[0, 1, 2], [3, 4, 5], [6, 7, 8], [0, 3, 6], [1, 4, 7], [2, 5, 8], [0, 4, 8], [2, 4, 6]];

type Ban = [Option<bool>; 9];

fn ket_thuc(b: &Ban) -> Option<i32> {
    for [i, j, k] in HANG {
        if let Some(la_x) = b[i] {
            if b[i] == b[j] && b[j] == b[k] {
                return Some(if la_x { 1 } else { -1 });
            }
        }
    }
    b.iter().all(|o| o.is_some()).then_some(0)
}

fn minimax(b: &mut Ban, la_x: bool, so_nut: &mut u32) -> i32 {
    *so_nut += 1;
    if let Some(diem) = ket_thuc(b) {
        return diem;
    }
    let mut tot = if la_x { -2 } else { 2 };
    for i in 0..9 {
        if b[i].is_none() {
            b[i] = Some(la_x);
            let v = minimax(b, !la_x, so_nut);
            b[i] = None;
            tot = if la_x { tot.max(v) } else { tot.min(v) };
        }
    }
    tot
}

fn alpha_beta(b: &mut Ban, la_x: bool, mut a: i32, mut be: i32, thu_tu: &[usize; 9], so_nut: &mut u32) -> i32 {
    *so_nut += 1;
    if let Some(diem) = ket_thuc(b) {
        return diem;
    }
    let mut tot = if la_x { -2 } else { 2 };
    for &i in thu_tu {
        if b[i].is_some() {
            continue;
        }
        b[i] = Some(la_x);
        let v = alpha_beta(b, !la_x, a, be, thu_tu, so_nut);
        b[i] = None;
        if la_x {
            tot = tot.max(v);
            a = a.max(tot);
        } else {
            tot = tot.min(v);
            be = be.min(tot);
        }
        if be <= a {
            break;
        }
    }
    tot
}

fn main() {
    let (mut b, mut so_nut) = ([None; 9], 0);
    let v = minimax(&mut b, true, &mut so_nut);
    println!("{} {}", v, so_nut);
    for thu_tu in [[0, 1, 2, 3, 4, 5, 6, 7, 8], [4, 0, 2, 6, 8, 1, 3, 5, 7]] {
        let mut so_nut = 0;
        let v = alpha_beta(&mut b, true, -2, 2, &thu_tu, &mut so_nut);
        println!("{} {}", v, so_nut);
    }
}
