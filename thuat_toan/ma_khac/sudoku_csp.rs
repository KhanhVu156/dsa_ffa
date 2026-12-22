type Bang = [[usize; 9]; 9];
type Mien = [[u16; 9]; 9];

fn lien_quan(r: usize, c: usize, i: usize, j: usize) -> bool {
    (r, c) != (i, j) && (r == i || c == j || (r / 3 == i / 3 && c / 3 == j / 3))
}

fn giai(b: &mut Bang, mien: &mut Mien, so_loi_goi: &mut u32) -> bool {
    *so_loi_goi += 1;
    let o_trong = (0..81).map(|o| (o / 9, o % 9)).filter(|&(i, j)| b[i][j] == 0);
    let Some((r, c)) = o_trong.min_by_key(|&(i, j)| mien[i][j].count_ones()) else {
        return true;
    };
    for v in 1..=9 {
        if mien[r][c] >> v & 1 == 0 {
            continue;
        }
        b[r][c] = v;
        let (mut bi_loai, mut rong) = (vec![], false);
        for i in 0..9 {
            for j in 0..9 {
                if b[i][j] == 0 && lien_quan(r, c, i, j) && mien[i][j] >> v & 1 == 1 {
                    mien[i][j] ^= 1 << v;
                    bi_loai.push((i, j));
                    rong |= mien[i][j] == 0;
                }
            }
        }
        if !rong && giai(b, mien, so_loi_goi) {
            return true;
        }
        for (i, j) in bi_loai {
            mien[i][j] |= 1 << v;
        }
        b[r][c] = 0;
    }
    false
}

fn main() {
    let mut b = [
        [5, 3, 0, 0, 7, 0, 0, 0, 0],
        [6, 0, 0, 1, 9, 5, 0, 0, 0],
        [0, 9, 8, 0, 0, 0, 0, 6, 0],
        [8, 0, 0, 0, 6, 0, 0, 0, 3],
        [4, 0, 0, 8, 0, 3, 0, 0, 1],
        [7, 0, 0, 0, 2, 0, 0, 0, 6],
        [0, 6, 0, 0, 0, 0, 2, 8, 0],
        [0, 0, 0, 4, 1, 9, 0, 0, 5],
        [0, 0, 0, 0, 8, 0, 0, 7, 9],
    ];
    let mut mien = [[0b1111111110; 9]; 9];
    for o in 0..81 {
        for p in 0..81 {
            let v = b[p / 9][p % 9];
            if v != 0 && lien_quan(o / 9, o % 9, p / 9, p % 9) {
                mien[o / 9][o % 9] &= !(1 << v);
            }
        }
    }
    let mut so_loi_goi = 0;
    giai(&mut b, &mut mien, &mut so_loi_goi);
    println!("{}", so_loi_goi);
    for hang in b {
        println!("{:?}", hang);
    }
}
