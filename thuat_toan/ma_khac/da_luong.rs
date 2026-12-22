use std::thread;

type MaTran = Vec<Vec<u32>>;

fn nhan_ma_tran_da_luong(a: &MaTran, b: &MaTran, so_luong: usize) -> MaTran {
    let mut c = vec![vec![0; b[0].len()]; a.len()];
    let khoi = a.len().div_ceil(so_luong);
    thread::scope(|s| {
        for (hang_a, hang_c) in a.chunks(khoi).zip(c.chunks_mut(khoi)) {
            s.spawn(move || {
                for (x, y) in hang_a.iter().zip(hang_c) {
                    for (j, o) in y.iter_mut().enumerate() {
                        *o = x.iter().zip(b).map(|(p, r)| p * r[j]).sum();
                    }
                }
            });
        }
    });
    c
}

fn sap_xep_tron_da_luong(a: &mut [u32], sau: u32) {
    if a.len() <= 1 {
        return;
    }
    let (trai, phai) = a.split_at_mut(a.len() / 2);
    if sau > 0 {
        thread::scope(|s| {
            s.spawn(|| sap_xep_tron_da_luong(trai, sau - 1));
            sap_xep_tron_da_luong(phai, sau - 1);
        });
    } else {
        sap_xep_tron_da_luong(trai, 0);
        sap_xep_tron_da_luong(phai, 0);
    }
    let (l, r) = (trai.to_vec(), phai.to_vec());
    let (mut i, mut j) = (0, 0);
    for o in a.iter_mut() {
        if j == r.len() || (i < l.len() && l[i] <= r[j]) {
            *o = l[i];
            i += 1;
        } else {
            *o = r[j];
            j += 1;
        }
    }
}

fn main() {
    let ma_tran = |f: fn(u32, u32) -> u32| -> MaTran { (0..60).map(|i| (0..60).map(|j| f(i, j)).collect()).collect() };
    let c = nhan_ma_tran_da_luong(&ma_tran(|i, j| (i * j + i) % 10), &ma_tran(|i, j| (i + 2 * j) % 10), 4);
    println!("{}", c.iter().flatten().sum::<u32>());
    println!("{:?}", &c[59][..5]);

    let mut a: Vec<u32> = (0..1000).map(|i| i * 7919 % 1009).collect();
    sap_xep_tron_da_luong(&mut a, 2);
    println!("{:?}", a.iter().step_by(100).collect::<Vec<_>>());
}
