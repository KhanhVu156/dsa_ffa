type Cay = Option<Box<Nut>>;

struct Nut {
    gt: u32,
    h: u32,
    trai: Cay,
    phai: Cay,
}

fn nut(gt: u32) -> Cay {
    Some(Box::new(Nut { gt, h: 1, trai: None, phai: None }))
}

fn chieu_cao_bst(day: impl Iterator<Item = u32>) -> u32 {
    let (mut goc, mut cao): (Cay, u32) = (None, 0);
    for x in day {
        let (mut g, mut sau) = (&mut goc, 1);
        while g.as_ref().is_some_and(|u| u.gt != x) {
            let u = g.as_mut().unwrap();
            g = if x < u.gt { &mut u.trai } else { &mut u.phai };
            sau += 1;
        }
        if g.is_none() {
            *g = nut(x);
            cao = cao.max(sau);
        }
    }
    cao
}

fn h(g: &Cay) -> u32 {
    g.as_ref().map_or(0, |u| u.h)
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

fn chen_cuoi(g: Cay, gt: u32) -> Cay {
    let Some(mut u) = g else { return nut(gt) };
    u.phai = chen_cuoi(u.phai.take(), gt);
    cap_nhat(&mut u);
    Some(if h(&u.phai) > h(&u.trai) + 1 { quay_trai(u) } else { u })
}

fn main() {
    let day = std::iter::successors(Some(5), |x| Some(x * 5 % 10007)).take(10006);
    println!("{}", chieu_cao_bst(day));
    println!("{}", h(&(1..=10000).fold(None, chen_cuoi)));
}
