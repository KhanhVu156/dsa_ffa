fn xoan_oc(m: &[Vec<i32>]) -> Vec<i32> {
    let mut kq = vec![];
    if m.is_empty() {
        return kq;
    }
    let (mut tren, mut duoi, mut trai, mut phai) = (0, m.len(), 0, m[0].len());
    while tren < duoi && trai < phai {
        kq.extend(&m[tren][trai..phai]);
        tren += 1;
        phai -= 1;
        kq.extend(m[tren..duoi].iter().map(|hang| hang[phai]));
        if tren < duoi {
            duoi -= 1;
            kq.extend(m[duoi][trai..phai].iter().rev());
        }
        if trai < phai {
            kq.extend(m[tren..duoi].iter().rev().map(|hang| hang[trai]));
            trai += 1;
        }
    }
    kq
}

fn main() {
    let m: Vec<Vec<i32>> = (0..4).map(|r| (1..=5).map(|c| r * 5 + c).collect()).collect();
    println!("{:?}", xoan_oc(&m));
}
