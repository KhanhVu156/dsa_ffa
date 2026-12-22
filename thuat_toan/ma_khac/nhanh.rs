fn sap_xep_nhanh(a: &mut [i32], l: i32, r: i32) {
    if l >= r {
        return;
    }
    let chot = a[((l + r) / 2) as usize];
    let (mut i, mut j) = (l, r);
    while i <= j {
        while a[i as usize] < chot {
            i += 1;
        }
        while a[j as usize] > chot {
            j -= 1;
        }
        if i <= j {
            a.swap(i as usize, j as usize);
            i += 1;
            j -= 1;
        }
    }
    sap_xep_nhanh(a, l, j);
    sap_xep_nhanh(a, i, r);
}

fn main() {
    let mut a = [6, 1, 7, 5, 3, 8, 2, 4];
    let cuoi = a.len() as i32 - 1;
    sap_xep_nhanh(&mut a, 0, cuoi);
    for v in a {
        print!("{} ", v);
    }
    println!();
}
