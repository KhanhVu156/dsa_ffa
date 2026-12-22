fn sap_xep_dem(a: &mut Vec<i32>) -> Option<usize> {
    let (lo, hi) = (*a.iter().min()?, *a.iter().max()?);
    let mut dem = vec![0; (hi - lo + 1) as usize];
    for x in a.drain(..) {
        dem[(x - lo) as usize] += 1;
    }
    for (v, &so_lan) in dem.iter().enumerate() {
        a.extend(std::iter::repeat_n(v as i32 + lo, so_lan));
    }
    None
}

fn sap_xep_thung(a: &mut Vec<i32>) -> Option<usize> {
    let (lo, hi) = (*a.iter().min()?, *a.iter().max()?);
    let k = a.len().isqrt().max(1);
    let rong = if hi == lo { 1.0 } else { (hi - lo) as f64 / k as f64 };
    let mut thung = vec![vec![]; k];
    for x in a.drain(..) {
        thung[(((x - lo) as f64 / rong) as usize).min(k - 1)].push(x);
    }
    for b in &mut thung {
        for i in 1..b.len() {
            let mut j = i;
            while j > 0 && b[j - 1] > b[j] {
                b.swap(j - 1, j);
                j -= 1;
            }
        }
        a.append(b);
    }
    None
}

fn sap_xep_chu_trinh(a: &mut Vec<i32>) -> Option<usize> {
    let mut ghi = 0;
    for bd in 0..a.len() {
        let mut x = a[bd];
        loop {
            let mut vt = bd + a[bd + 1..].iter().filter(|&&y| y < x).count();
            if vt == bd && a[bd] == x {
                break;
            }
            while vt != bd && a[vt] == x {
                vt += 1;
            }
            std::mem::swap(&mut a[vt], &mut x);
            ghi += 1;
            if vt == bd {
                break;
            }
        }
    }
    Some(ghi)
}

fn sap_xep_chan_le(a: &mut Vec<i32>) -> Option<usize> {
    let (mut pha, mut xong) = (0, false);
    while !xong {
        xong = true;
        for bd in [1, 0] {
            for i in (bd..a.len() - 1).step_by(2) {
                if a[i] > a[i + 1] {
                    a.swap(i, i + 1);
                    xong = false;
                }
            }
            pha += 1;
        }
    }
    Some(pha)
}

fn nhanh_lomuto(a: &mut [i32]) -> usize {
    if a.len() <= 1 {
        return 0;
    }
    let (hi, mut i) = (a.len() - 1, 0);
    for j in 0..hi {
        if a[j] < a[hi] {
            a.swap(i, j);
            i += 1;
        }
    }
    a.swap(i, hi);
    let (trai, phai) = a.split_at_mut(i);
    hi + nhanh_lomuto(trai) + nhanh_lomuto(&mut phai[1..])
}

fn sap_xep_nhanh_lomuto(a: &mut Vec<i32>) -> Option<usize> {
    Some(nhanh_lomuto(a))
}

fn sap_xep_tron_duoi_len(a: &mut Vec<i32>) -> Option<usize> {
    let (mut w, mut luot) = (1, 0);
    while w < a.len() {
        let mut b = Vec::with_capacity(a.len());
        for doan in a.chunks(2 * w) {
            let (l, r) = doan.split_at(w.min(doan.len()));
            let (mut i, mut j) = (0, 0);
            while i < l.len() || j < r.len() {
                if j == r.len() || (i < l.len() && l[i] <= r[j]) {
                    b.push(l[i]);
                    i += 1;
                } else {
                    b.push(r[j]);
                    j += 1;
                }
            }
        }
        *a = b;
        w *= 2;
        luot += 1;
    }
    Some(luot)
}

fn main() {
    let goc = vec![29, 25, 3, 49, 9, 37, 21, 43, 3, -4, 18, 0];
    for ham in [
        sap_xep_dem,
        sap_xep_thung,
        sap_xep_chu_trinh,
        sap_xep_chan_le,
        sap_xep_nhanh_lomuto,
        sap_xep_tron_duoi_len,
    ] {
        let mut a = goc.clone();
        match ham(&mut a) {
            Some(dem) => println!("{:?} {}", a, dem),
            None => println!("{:?}", a),
        }
    }
}
