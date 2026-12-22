fn ke_tiep(x: &mut [u32], n: u32) -> bool {
    for i in (0..x.len()).rev() {
        if x[i] < n {
            x[i] += 1;
            return true;
        }
        x[i] = 1;
    }
    false
}

fn main() {
    let mut x = [1; 2];
    loop {
        println!("{:?}", x);
        if !ke_tiep(&mut x, 3) {
            break;
        }
    }
}
