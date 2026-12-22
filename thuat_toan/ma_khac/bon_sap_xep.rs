type Dem = (usize, usize);

fn doi_cho(a: &mut [i32]) -> Dem {
    let (mut so_sanh, mut doi) = (0, 0);
    for i in 0..a.len() - 1 {
        for j in i + 1..a.len() {
            so_sanh += 1;
            if a[j] < a[i] {
                a.swap(i, j);
                doi += 1;
            }
        }
    }
    (so_sanh, doi)
}

fn lua_chon(a: &mut [i32]) -> Dem {
    let (mut so_sanh, mut doi) = (0, 0);
    for i in 0..a.len() - 1 {
        let mut m = i;
        for j in i + 1..a.len() {
            so_sanh += 1;
            if a[j] < a[m] {
                m = j;
            }
        }
        if m != i {
            a.swap(i, m);
            doi += 1;
        }
    }
    (so_sanh, doi)
}

fn chen(a: &mut [i32]) -> Dem {
    let (mut so_sanh, mut doi) = (0, 0);
    for i in 1..a.len() {
        let x = a[i];
        let mut j = i;
        while j > 0 {
            so_sanh += 1;
            if a[j - 1] <= x {
                break;
            }
            a[j] = a[j - 1];
            doi += 1;
            j -= 1;
        }
        a[j] = x;
    }
    (so_sanh, doi)
}

fn noi_bot(a: &mut [i32]) -> Dem {
    let (mut so_sanh, mut doi) = (0, 0);
    for i in 0..a.len() - 1 {
        let truoc = doi;
        for j in (i + 1..a.len()).rev() {
            so_sanh += 1;
            if a[j] < a[j - 1] {
                a.swap(j, j - 1);
                doi += 1;
            }
        }
        if doi == truoc {
            break;
        }
    }
    (so_sanh, doi)
}

fn main() {
    let cac_ham: [fn(&mut [i32]) -> Dem; 4] = [doi_cho, lua_chon, chen, noi_bot];
    for sap_xep in cac_ham {
        let mut a = [8, 3, 5, 1, 9, 2];
        let (so_sanh, doi) = sap_xep(&mut a);
        print!("{} {} ", so_sanh, doi);
        for v in a {
            print!("{} ", v);
        }
        println!();
    }
}
