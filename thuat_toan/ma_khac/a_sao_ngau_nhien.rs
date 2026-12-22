use std::cmp::Reverse;
use std::collections::BinaryHeap;

const N: usize = 40;
type BanDo = [[bool; N]; N];

fn sinh_ban_do() -> BanDo {
    let mut tuong = [[false; N]; N];
    for i in 0..N {
        for j in 0..N {
            tuong[i][j] = (i * 7 + j * 13 + i * j) % 11 < 3;
        }
    }
    tuong[0][0] = false;
    tuong[N - 1][N - 1] = false;
    tuong
}

fn tim_duong(tuong: &BanDo, dung_h: bool) -> Option<(usize, usize)> {
    let h = |i: usize, j: usize| if dung_h { 2 * (N - 1) - i - j } else { 0 };
    let mut g = [[usize::MAX; N]; N];
    let mut da_xet = [[false; N]; N];
    let mut pq = BinaryHeap::from([Reverse((h(0, 0), 0, 0, 0))]);
    let mut so_o = 0;
    while let Some(Reverse((_, gu, i, j))) = pq.pop() {
        if std::mem::replace(&mut da_xet[i][j], true) {
            continue;
        }
        so_o += 1;
        if (i, j) == (N - 1, N - 1) {
            return Some((gu, so_o));
        }
        let ke = [(i, j + 1), (i + 1, j), (i, j.wrapping_sub(1)), (i.wrapping_sub(1), j)];
        for (x, y) in ke {
            if x < N && y < N && !tuong[x][y] && gu + 1 < g[x][y] {
                g[x][y] = gu + 1;
                pq.push(Reverse((gu + 1 + h(x, y), gu + 1, x, y)));
            }
        }
    }
    None
}

fn main() {
    let tuong = sinh_ban_do();
    let (do_dai, o_a_sao) = tim_duong(&tuong, true).unwrap();
    let (_, o_dijkstra) = tim_duong(&tuong, false).unwrap();
    println!("{} {}", do_dai, (o_a_sao < o_dijkstra) as u8);
}
