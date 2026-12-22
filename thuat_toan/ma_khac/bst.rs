type Cay = Option<Box<Nut>>;

struct Nut {
    gt: i32,
    trai: Cay,
    phai: Cay,
}

fn chen(g: &mut Cay, gt: i32) {
    match g {
        None => *g = Some(Box::new(Nut { gt, trai: None, phai: None })),
        Some(u) if gt < u.gt => chen(&mut u.trai, gt),
        Some(u) if gt > u.gt => chen(&mut u.phai, gt),
        _ => {}
    }
}

fn tim(mut g: &Cay, gt: i32) -> bool {
    while let Some(u) = g {
        if u.gt == gt {
            return true;
        }
        g = if gt < u.gt { &u.trai } else { &u.phai };
    }
    false
}

fn nho_nhat(mut u: &Nut) -> i32 {
    while let Some(t) = &u.trai {
        u = t;
    }
    u.gt
}

fn xoa(g: Cay, gt: i32) -> Cay {
    let mut u = g?;
    if gt < u.gt {
        u.trai = xoa(u.trai.take(), gt);
    } else if gt > u.gt {
        u.phai = xoa(u.phai.take(), gt);
    } else {
        if u.trai.is_none() || u.phai.is_none() {
            return u.trai.or(u.phai);
        }
        u.gt = nho_nhat(u.phai.as_ref().unwrap());
        u.phai = xoa(u.phai.take(), u.gt);
    }
    Some(u)
}

fn duyet_giua(g: &Cay, kq: &mut Vec<i32>) {
    if let Some(u) = g {
        duyet_giua(&u.trai, kq);
        kq.push(u.gt);
        duyet_giua(&u.phai, kq);
    }
}

fn duyet_truoc(g: &Cay, kq: &mut Vec<i32>) {
    if let Some(u) = g {
        kq.push(u.gt);
        duyet_truoc(&u.trai, kq);
        duyet_truoc(&u.phai, kq);
    }
}

fn main() {
    let mut g = None;
    for x in [50, 30, 70, 20, 40, 60, 80] {
        chen(&mut g, x);
    }
    println!("{}", tim(&g, 40) as u8);
    let mut giua = vec![];
    duyet_giua(&g, &mut giua);
    println!("{:?}", giua);

    for x in [20, 30, 70] {
        g = xoa(g, x);
    }
    let (mut giua, mut truoc) = (vec![], vec![]);
    duyet_giua(&g, &mut giua);
    duyet_truoc(&g, &mut truoc);
    println!("{:?}\n{:?}", giua, truoc);
}
