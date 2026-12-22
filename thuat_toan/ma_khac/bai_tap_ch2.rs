fn lon_thu_k(mut a: Vec<i32>, k: usize) -> i32 {
    let (mut l, mut r) = (0i32, a.len() as i32 - 1);
    let dich = k as i32 - 1;
    while l < r {
        let chot = a[((l + r) / 2) as usize];
        let (mut i, mut j) = (l, r);
        while i <= j {
            while a[i as usize] > chot {
                i += 1;
            }
            while a[j as usize] < chot {
                j -= 1;
            }
            if i <= j {
                a.swap(i as usize, j as usize);
                i += 1;
                j -= 1;
            }
        }
        if dich <= j {
            r = j;
        } else if dich >= i {
            l = i;
        } else {
            break;
        }
    }
    a[dich as usize]
}

fn can_bac_hai_nguyen(n: u64) -> u64 {
    let (mut l, mut r) = (0, n + 1);
    while l < r {
        let t = (l + r) / 2;
        if t * t > n {
            r = t;
        } else {
            l = t + 1;
        }
    }
    l - 1
}

fn main() {
    let a = vec![5, 3, 8, 3, 1, 9, 3, 8];
    let mut b = a.clone();
    b.sort();

    let dau = b.partition_point(|&v| v < 8);
    let cuoi = b.partition_point(|&v| v <= 8) - 1;
    println!("{}\n{} {}", dau, dau, cuoi);

    let (mut i, mut j) = (0, b.len() - 1);
    while i < j && b[i] + b[j] != 11 {
        if b[i] + b[j] < 11 {
            i += 1;
        } else {
            j -= 1;
        }
    }
    if i < j {
        println!("{} {}", b[i], b[j]);
    }

    println!("{}\n{}", lon_thu_k(a, 2), can_bac_hai_nguyen(11));
}
