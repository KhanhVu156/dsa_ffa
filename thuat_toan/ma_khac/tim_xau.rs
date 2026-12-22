type KetQua = (Vec<usize>, u32);

fn bang_lps(p: &[u8]) -> Vec<usize> {
    let (mut lps, mut j) = (vec![0; p.len()], 0);
    for i in 1..p.len() {
        while j > 0 && p[i] != p[j] {
            j = lps[j - 1];
        }
        if p[i] == p[j] {
            j += 1;
        }
        lps[i] = j;
    }
    lps
}

fn kmp(t: &[u8], p: &[u8]) -> KetQua {
    let lps = bang_lps(p);
    let (mut j, mut kq, mut so_sanh) = (0, vec![], 0);
    for (i, &c) in t.iter().enumerate() {
        loop {
            so_sanh += 1;
            if c == p[j] {
                j += 1;
                break;
            }
            if j == 0 {
                break;
            }
            j = lps[j - 1];
        }
        if j == p.len() {
            kq.push(i + 1 - j);
            j = lps[j - 1];
        }
    }
    (kq, so_sanh)
}

fn ngay_tho(t: &[u8], p: &[u8]) -> KetQua {
    let (mut kq, mut so_sanh) = (vec![], 0);
    for (i, cua_so) in t.windows(p.len()).enumerate() {
        let khop = cua_so.iter().zip(p).take_while(|(a, b)| a == b).count();
        so_sanh += p.len().min(khop + 1) as u32;
        if khop == p.len() {
            kq.push(i);
        }
    }
    (kq, so_sanh)
}

fn rabin_karp(t: &[u8], p: &[u8]) -> KetQua {
    const CO_SO: i32 = 256;
    const MOD: i32 = 101;
    let m = p.len();
    let h = (1..m).fold(1, |h, _| h * CO_SO % MOD);
    let bam = |s: &[u8]| s.iter().fold(0, |h, &c| (h * CO_SO + c as i32) % MOD);
    let (hp, mut ht) = (bam(p), bam(&t[..m]));
    let (mut kq, mut bao_gia) = (vec![], 0);
    for i in 0..=t.len() - m {
        if hp == ht {
            if &t[i..i + m] == p {
                kq.push(i);
            } else {
                bao_gia += 1;
            }
        }
        if i + m < t.len() {
            ht = ((ht - t[i] as i32 * h) * CO_SO + t[i + m] as i32).rem_euclid(MOD);
        }
    }
    (kq, bao_gia)
}

fn main() {
    let (t, p) = (b"abcabdabcabcabdabcabdabd", b"abcabd");
    for ham in [kmp, ngay_tho, rabin_karp] {
        let (vi_tri, dem) = ham(t, p);
        println!("{:?} {}", vi_tri, dem);
    }
}
