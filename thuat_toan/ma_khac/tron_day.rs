fn tron_hai_day(a: &[i32], b: &[i32]) -> Vec<i32> {
    let mut c = Vec::with_capacity(a.len() + b.len());
    let (mut i, mut j) = (0, 0);
    while i < a.len() && j < b.len() {
        if a[i] <= b[j] {
            c.push(a[i]);
            i += 1;
        } else {
            c.push(b[j]);
            j += 1;
        }
    }
    c.extend_from_slice(&a[i..]);
    c.extend_from_slice(&b[j..]);
    c
}

fn main() {
    for v in tron_hai_day(&[1, 4, 9, 12], &[2, 3, 10, 15, 20]) {
        print!("{} ", v);
    }
    println!();
}
