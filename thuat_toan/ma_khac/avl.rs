type Cay = Option<Box<Nut>>;

struct Nut {
    gt: i32,
    h: i32,
    trai: Cay,
    phai: Cay,
}

fn h(g: &Cay) -> i32 {
    g.as_ref().map_or(0, |u| u.h)
}

fn he_so(g: &Cay) -> i32 {
    g.as_ref().map_or(0, |u| h(&u.trai) - h(&u.phai))
}

fn cap_nhat(u: &mut Nut) {
    u.h = 1 + h(&u.trai).max(h(&u.phai));
}

fn quay_trai(mut x: Box<Nut>) -> Box<Nut> {
    let mut y = x.phai.take().unwrap();
    x.phai = y.trai.take();
    cap_nhat(&mut x);
    y.trai = Some(x);
    cap_nhat(&mut y);
    y
}

fn quay_phai(mut y: Box<Nut>) -> Box<Nut> {
    let mut x = y.trai.take().unwrap();
    y.trai = x.phai.take();
    cap_nhat(&mut y);
    x.phai = Some(y);
    cap_nhat(&mut x);
    x
}

fn can_bang_lai(mut g: Box<Nut>) -> Box<Nut> {
    cap_nhat(&mut g);
    match h(&g.trai) - h(&g.phai) {
        2 => {
            if he_so(&g.trai) < 0 {
                g.trai = g.trai.take().map(quay_trai);
            }
            quay_phai(g)
        }
        -2 => {
            if he_so(&g.phai) > 0 {
                g.phai = g.phai.take().map(quay_phai);
            }
            quay_trai(g)
        }
        _ => g,
    }
}

fn chen(g: Cay, gt: i32) -> Cay {
    let Some(mut u) = g else {
        return Some(Box::new(Nut { gt, h: 1, trai: None, phai: None }));
    };
    if gt < u.gt {
        u.trai = chen(u.trai.take(), gt);
    } else if gt > u.gt {
        u.phai = chen(u.phai.take(), gt);
    }
    Some(can_bang_lai(u))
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
        let mut ke_vi = u.phai.as_ref().unwrap();
        while let Some(t) = &ke_vi.trai {
            ke_vi = t;
        }
        u.gt = ke_vi.gt;
        u.phai = xoa(u.phai.take(), u.gt);
    }
    Some(can_bang_lai(u))
}

fn duyet_truoc(g: &Cay, kq: &mut Vec<i32>) {
    if let Some(u) = g {
        kq.push(u.gt);
        duyet_truoc(&u.trai, kq);
        duyet_truoc(&u.phai, kq);
    }
}

fn main() {
    let mut g = [10, 20, 30, 40, 50, 25].into_iter().fold(None, chen);
    let mut truoc = vec![];
    duyet_truoc(&g, &mut truoc);
    println!("{:?}\n{}", truoc, h(&g));

    g = xoa(g, 10);
    truoc.clear();
    duyet_truoc(&g, &mut truoc);
    println!("{:?}", truoc);
}
