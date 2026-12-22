fn ke_tiep(x: &mut [u8]) -> bool {
    for i in (0..x.len()).rev() {
        if x[i] == 0 {
            x[i] = 1;
            return true;
        }
        x[i] = 0;
    }
    false
}

fn main() {
    let mut x = [0u8; 4];
    loop {
        for b in x {
            print!("{}", b);
        }
        println!();
        if !ke_tiep(&mut x) {
            break;
        }
    }
}
