fn sap_xep_noi_bot(a: &mut [i32]) {
    let (n, mut so_sanh, mut doi_cho) = (a.len(), 0, 0);
    for i in 0..n - 1 {
        let mut doi = false;
        for j in (i + 1..n).rev() {
            so_sanh += 1;
            if a[j] < a[j - 1] {
                a.swap(j, j - 1);
                doi_cho += 1;
                doi = true;
            }
        }
        for v in a.iter() {
            print!("{} ", v);
        }
        println!(" {}", doi as u8);
        if !doi {
            break;
        }
    }
    println!("{} {}", so_sanh, doi_cho);
}

fn main() {
    let mut a = [8, 3, 5, 1, 9, 2];
    sap_xep_noi_bot(&mut a);
}
