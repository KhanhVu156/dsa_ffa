fn tim_tuyen_tinh(a: &[i64], x: i64) -> Option<usize> {
    a.iter().position(|&v| v == x)
}

fn tim_nhi_phan(a: &[i64], x: i64) -> Option<usize> {
    let (mut l, mut r) = (0, a.len());
    while l < r {
        let giua = l + (r - l) / 2;
        if a[giua] == x {
            return Some(giua);
        }
        if a[giua] < x {
            l = giua + 1;
        } else {
            r = giua;
        }
    }
    None
}

fn tim_noi_suy(a: &[i64], x: i64) -> Option<usize> {
    let (mut l, mut r) = (0, a.len() as i64 - 1);
    while l <= r && a[l as usize] <= x && x <= a[r as usize] {
        let (al, ar) = (a[l as usize], a[r as usize]);
        if al == ar {
            return Some(l as usize);
        }
        let p = l + (x - al) * (r - l) / (ar - al);
        if a[p as usize] == x {
            return Some(p as usize);
        }
        if a[p as usize] < x {
            l = p + 1;
        } else {
            r = p - 1;
        }
    }
    None
}

fn main() {
    let a = [2, 5, 8, 12, 16, 23, 38, 56, 72, 91];
    for tim in [tim_tuyen_tinh, tim_nhi_phan, tim_noi_suy] {
        match tim(&a, 23) {
            Some(i) => print!("{} ", i),
            None => print!("-1 "),
        }
    }
    println!();
}
