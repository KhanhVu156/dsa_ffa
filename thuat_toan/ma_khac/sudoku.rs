type Bang = [[u8; 9]; 9];

fn hop_le(b: &Bang, r: usize, c: usize, v: u8) -> bool {
    (0..9).all(|i| b[r][i] != v && b[i][c] != v && b[r / 3 * 3 + i / 3][c / 3 * 3 + i % 3] != v)
}

fn giai(b: &mut Bang, so_loi_goi: &mut u32) -> bool {
    *so_loi_goi += 1;
    for r in 0..9 {
        for c in 0..9 {
            if b[r][c] != 0 {
                continue;
            }
            for v in 1..=9 {
                if hop_le(b, r, c, v) {
                    b[r][c] = v;
                    if giai(b, so_loi_goi) {
                        return true;
                    }
                    b[r][c] = 0;
                }
            }
            return false;
        }
    }
    true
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
    let mut so_loi_goi = 0;
    giai(&mut b, &mut so_loi_goi);
    println!("{}", so_loi_goi);
    for hang in b {
        println!("{:?}", hang);
    }
}
