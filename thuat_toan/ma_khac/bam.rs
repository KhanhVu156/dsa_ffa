fn bam_xau(s: &str, m: u32) -> u32 {
    s.chars().fold(0, |h, c| (h * 31 + c as u32) % m)
}

fn bam_chuoi(khoa: &[usize], m: usize) -> (Vec<Vec<usize>>, u32) {
    let (mut o, mut va_cham) = (vec![vec![]; m], 0);
    for &k in khoa {
        let b = &mut o[k % m];
        if !b.contains(&k) {
            va_cham += !b.is_empty() as u32;
            b.push(k);
        }
    }
    (o, va_cham)
}

fn bam_do_tuyen_tinh(khoa: &[usize], m: usize) -> (Vec<Option<usize>>, u32) {
    let (mut o, mut va_cham) = (vec![None; m], 0);
    for &k in khoa {
        let mut i = k % m;
        while o[i].is_some_and(|x| x != k) {
            va_cham += 1;
            i = (i + 1) % m;
        }
        o[i] = Some(k);
    }
    (o, va_cham)
}

fn main() {
    let khoa = [54, 26, 93, 17, 77, 31, 44, 55, 20, 65];
    let (chuoi, va_cham) = bam_chuoi(&khoa, 11);
    for o in chuoi {
        println!("{:?}", o);
    }
    println!("{}", va_cham);

    let (bang, va_cham) = bam_do_tuyen_tinh(&khoa, 11);
    for o in bang {
        print!("{} ", o.map_or(-1, |k| k as i32));
    }
    println!("\n{}\n{}", va_cham, bam_xau("hello", 101));
}
