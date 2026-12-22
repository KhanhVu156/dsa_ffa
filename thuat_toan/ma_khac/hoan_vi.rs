fn hoan_vi_ke_tiep(x: &mut [i32]) -> bool {
    let n = x.len();
    let Some(i) = (0..n - 1).rev().find(|&i| x[i] < x[i + 1]) else {
        return false;
    };
    let j = (i + 1..n).rev().find(|&j| x[j] > x[i]).unwrap();
    x.swap(i, j);
    x[i + 1..].reverse();
    true
}

fn main() {
    let mut x = [1, 2, 3, 4];
    loop {
        println!("{:?}", x);
        if !hoan_vi_ke_tiep(&mut x) {
            break;
        }
    }
}
