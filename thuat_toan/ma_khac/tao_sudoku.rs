type Bang = [[u8; 9]; 9];

struct NgauNhien(u64);

impl NgauNhien {
    fn so(&mut self, n: usize) -> usize {
        self.0 ^= self.0 << 13;
        self.0 ^= self.0 >> 7;
        self.0 ^= self.0 << 17;
        (self.0 % n as u64) as usize
    }

    fn xao_tron<T>(&mut self, a: &mut [T]) {
        for i in (1..a.len()).rev() {
            a.swap(i, self.so(i + 1));
        }
    }
}

fn hop_le(b: &Bang, r: usize, c: usize, v: u8) -> bool {
    (0..9).all(|i| b[r][i] != v && b[i][c] != v && b[r / 3 * 3 + i / 3][c / 3 * 3 + i % 3] != v)
}

fn lap_day(b: &mut Bang, o: usize, rng: &mut NgauNhien) -> bool {
    if o == 81 {
        return true;
    }
    let mut gia_tri = [1, 2, 3, 4, 5, 6, 7, 8, 9];
    rng.xao_tron(&mut gia_tri);
    for v in gia_tri {
        if hop_le(b, o / 9, o % 9, v) {
            b[o / 9][o % 9] = v;
            if lap_day(b, o + 1, rng) {
                return true;
            }
            b[o / 9][o % 9] = 0;
        }
    }
    false
}

fn dem_nghiem(b: &mut Bang, toi_da: u32) -> u32 {
    let Some(o) = (0..81).find(|o| b[o / 9][o % 9] == 0) else {
        return 1;
    };
    let mut dem = 0;
    for v in 1..=9 {
        if dem < toi_da && hop_le(b, o / 9, o % 9, v) {
            b[o / 9][o % 9] = v;
            dem += dem_nghiem(b, toi_da - dem);
            b[o / 9][o % 9] = 0;
        }
    }
    dem
}

fn main() {
    let mut rng = NgauNhien(2024);
    let mut b = [[0; 9]; 9];
    lap_day(&mut b, 0, &mut rng);

    let mut thu_tu: Vec<usize> = (0..81).collect();
    rng.xao_tron(&mut thu_tu);
    let mut da_xoa = 0;
    for o in thu_tu {
        if da_xoa == 40 {
            break;
        }
        let giu = std::mem::take(&mut b[o / 9][o % 9]);
        if dem_nghiem(&mut b, 2) == 1 {
            da_xoa += 1;
        } else {
            b[o / 9][o % 9] = giu;
        }
    }
    println!("{} {}", da_xoa, dem_nghiem(&mut b, 2));
}
