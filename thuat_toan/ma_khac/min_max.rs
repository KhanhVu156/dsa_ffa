fn min_max(a: &[i32], so_sanh: &mut u32) -> (i32, i32) {
    match a {
        [x] => (*x, *x),
        [x, y] => {
            *so_sanh += 1;
            if x < y {
                (*x, *y)
            } else {
                (*y, *x)
            }
        }
        _ => {
            let (trai, phai) = a.split_at(a.len() / 2);
            let (min1, max1) = min_max(trai, so_sanh);
            let (min2, max2) = min_max(phai, so_sanh);
            *so_sanh += 2;
            (min1.min(min2), max1.max(max2))
        }
    }
}

fn main() {
    let mut so_sanh = 0;
    let (nho, lon) = min_max(&[7, 2, 9, 4, 1, 6, 8, 3], &mut so_sanh);
    println!("{} {} {}", nho, lon, so_sanh);
}
