use std::cmp::Reverse;
use std::collections::{BinaryHeap, HashMap, HashSet};

type O = (usize, usize);

fn a_sao(ban_do: &[&[u8]], s: O, g_dich: O, dung_h: bool) -> Option<(usize, usize)> {
    let h = |o: O| if dung_h { o.0.abs_diff(g_dich.0) + o.1.abs_diff(g_dich.1) } else { 0 };
    let mut g = HashMap::from([(s, 0)]);
    let mut da_xet = HashSet::new();
    let mut pq = BinaryHeap::from([Reverse((h(s), 0, s))]);
    while let Some(Reverse((_, gu, u))) = pq.pop() {
        if !da_xet.insert(u) {
            continue;
        }
        if u == g_dich {
            return Some((gu, da_xet.len()));
        }
        let (i, j) = u;
        for v in [(i, j + 1), (i + 1, j), (i, j - 1), (i - 1, j)] {
            if ban_do[v.0][v.1] != b'#' && gu + 1 < *g.get(&v).unwrap_or(&usize::MAX) {
                g.insert(v, gu + 1);
                pq.push(Reverse((gu + 1 + h(v), gu + 1, v)));
            }
        }
    }
    None
}

fn main() {
    let ban_do: [&[u8]; 9] = [
        b"####################",
        b"#..................#",
        b"#..................#",
        b"#........#.........#",
        b"#.S......#......G..#",
        b"#........#.........#",
        b"#..................#",
        b"#..................#",
        b"####################",
    ];
    for dung_h in [true, false] {
        let (do_dai, so_o) = a_sao(&ban_do, (4, 2), (4, 16), dung_h).unwrap();
        println!("{} {}", do_dai, so_o);
    }
}
