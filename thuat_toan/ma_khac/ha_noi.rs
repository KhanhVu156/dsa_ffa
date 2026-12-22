fn thap_ha_noi(n: u32, a: char, b: char, c: char) {
    if n == 0 {
        return;
    }
    thap_ha_noi(n - 1, a, c, b);
    println!("{} {} {}", n, a, c);
    thap_ha_noi(n - 1, b, a, c);
}

fn main() {
    thap_ha_noi(3, 'A', 'B', 'C');
}
