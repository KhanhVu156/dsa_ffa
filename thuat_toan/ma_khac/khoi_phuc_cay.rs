use std::collections::VecDeque;

type Cay = Option<Box<Nut>>;

struct Nut {
    gt: i32,
    trai: Cay,
    phai: Cay,
}

fn khoi_phuc(truoc: &[i32], giua: &[i32]) -> Cay {
    let (&gt, con_lai) = truoc.split_first()?;
    let k = giua.iter().position(|&x| x == gt)?;
    Some(Box::new(Nut {
        gt,
        trai: khoi_phuc(&con_lai[..k], &giua[..k]),
        phai: khoi_phuc(&con_lai[k..], &giua[k + 1..]),
    }))
}

fn duyet_sau(g: &Cay, kq: &mut Vec<i32>) {
    if let Some(u) = g {
        duyet_sau(&u.trai, kq);
        duyet_sau(&u.phai, kq);
        kq.push(u.gt);
    }
}

fn duyet_theo_muc(g: &Cay) -> Vec<i32> {
    let (mut kq, mut q) = (vec![], VecDeque::from([g]));
    while let Some(o) = q.pop_front() {
        if let Some(u) = o {
            kq.push(u.gt);
            q.push_back(&u.trai);
            q.push_back(&u.phai);
        }
    }
    kq
}

fn la_bst(g: &Cay, lo: Option<i32>, hi: Option<i32>) -> bool {
    let Some(u) = g else { return true };
    lo.is_none_or(|x| x < u.gt)
        && hi.is_none_or(|x| u.gt < x)
        && la_bst(&u.trai, lo, Some(u.gt))
        && la_bst(&u.phai, Some(u.gt), hi)
}

fn lca(g: &Cay, a: i32, b: i32) -> Option<i32> {
    let u = g.as_ref()?;
    if u.gt == a || u.gt == b {
        return Some(u.gt);
    }
    match (lca(&u.trai, a, b), lca(&u.phai, a, b)) {
        (Some(_), Some(_)) => Some(u.gt),
        (t, p) => t.or(p),
    }
}

fn main() {
    let g = khoi_phuc(&[50, 30, 20, 40, 70, 60, 80], &[20, 30, 40, 50, 60, 70, 80]);
    let mut sau = vec![];
    duyet_sau(&g, &mut sau);
    println!("{:?}\n{:?}", sau, duyet_theo_muc(&g));
    println!("{} {}", la_bst(&g, None, None) as u8, lca(&g, 20, 40).unwrap());
}
