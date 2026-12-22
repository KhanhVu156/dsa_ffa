fn sap_xep_chen(a: &mut [i32]) {
    let (mut so_sanh, mut di_chuyen) = (0, 0);
    for i in 1..a.len() {
        let x = a[i];
        let (mut j, mut dc) = (i, 0);
        while j > 0 {
            so_sanh += 1;
            if a[j - 1] <= x {
                break;
            }
            a[j] = a[j - 1];
            dc += 1;
            j -= 1;
        }
        a[j] = x;
        di_chuyen += dc;
        for v in a.iter() {
            print!("{} ", v);
        }
        println!(" {}", dc);
    }
    println!("{} {}", so_sanh, di_chuyen);
}

fn main() {
    let mut a = [8, 3, 5, 1, 9, 2];
    sap_xep_chen(&mut a);
}
