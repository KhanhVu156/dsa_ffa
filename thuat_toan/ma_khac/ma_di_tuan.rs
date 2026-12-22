const N: usize = 6;
const NUOC_MA: [(i32, i32); 8] = [(2, 1), (1, 2), (-1, 2), (-2, 1), (-2, -1), (-1, -2), (1, -2), (2, -1)];

type Ban = [[u32; N]; N];

fn cac_nuoc(ban: &Ban, r: usize, c: usize) -> Vec<(usize, usize)> {
    NUOC_MA
        .iter()
        .map(|&(dr, dc)| (r as i32 + dr, c as i32 + dc))
        .filter(|&(r, c)| (0..N as i32).contains(&r) && (0..N as i32).contains(&c))
        .map(|(r, c)| (r as usize, c as usize))
        .filter(|&(r, c)| ban[r][c] == 0)
        .collect()
}

fn thu(ban: &mut Ban, r: usize, c: usize, buoc: u32, so_nut: &mut u32) -> bool {
    *so_nut += 1;
    ban[r][c] = buoc;
    if buoc as usize == N * N {
        return true;
    }
    let mut ung_vien = cac_nuoc(ban, r, c);
    ung_vien.sort_by_key(|&(r, c)| cac_nuoc(ban, r, c).len());
    for (rr, cc) in ung_vien {
        if thu(ban, rr, cc, buoc + 1, so_nut) {
            return true;
        }
    }
    ban[r][c] = 0;
    false
}

fn main() {
    let mut ban = [[0; N]; N];
    let mut so_nut = 0;
    thu(&mut ban, 0, 0, 1, &mut so_nut);
    println!("{}", so_nut);
    for hang in ban {
        for v in hang {
            print!("{:3}", v);
        }
        println!();
    }
}
