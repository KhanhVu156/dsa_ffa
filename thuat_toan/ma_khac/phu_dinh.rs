use std::cmp::Reverse;
use std::collections::BTreeSet;

type Canh = [(usize, usize)];
type Tap = BTreeSet<usize>;

fn phu_dinh_an(n: usize, canh: &Canh) -> Tap {
    let mut ke = vec![Tap::new(); n];
    for &(u, v) in canh {
        ke[u].insert(v);
        ke[v].insert(u);
    }
    let mut thu_tu: Vec<usize> = (0..n).collect();
    thu_tu.sort_by_key(|&v| Reverse(ke[v].len()));
    let mut c = Tap::new();
    for v in thu_tu {
        if ke[v].is_disjoint(&c) {
            c.insert(v);
        }
    }
    c
}

fn phu_dinh_xap_xi_2(canh: &Canh) -> Tap {
    let mut c = Tap::new();
    for (u, v) in canh {
        if !c.contains(u) && !c.contains(v) {
            c.extend([u, v]);
        }
    }
    c
}

fn phu_dinh_tham_lam_bac(n: usize, canh: &Canh) -> Tap {
    let (mut con, mut c) = (canh.to_vec(), Tap::new());
    while !con.is_empty() {
        let bac = |x: usize| con.iter().filter(|e| e.0 == x || e.1 == x).count();
        let v = (0..n).min_by_key(|&x| Reverse(bac(x))).unwrap();
        c.insert(v);
        con.retain(|e| e.0 != v && e.1 != v);
    }
    c
}

fn phu_dinh_toi_uu(n: usize, canh: &Canh) -> Tap {
    let co = |tap: u32, v: usize| tap >> v & 1 == 1;
    let tot = (0..1u32 << n)
        .filter(|&tap| canh.iter().all(|&(u, v)| co(tap, u) || co(tap, v)))
        .min_by_key(|tap| (tap.count_ones(), Reverse(tap.reverse_bits())))
        .unwrap();
    (0..n).filter(|&v| co(tot, v)).collect()
}

fn main() {
    let canh = [(0, 1), (0, 2), (1, 3), (2, 3), (3, 4), (4, 5), (4, 6), (5, 6)];
    for c in [
        phu_dinh_an(7, &canh),
        phu_dinh_xap_xi_2(&canh),
        phu_dinh_tham_lam_bac(7, &canh),
        phu_dinh_toi_uu(7, &canh),
    ] {
        println!("{:?}", c.iter().collect::<Vec<_>>());
    }
}
