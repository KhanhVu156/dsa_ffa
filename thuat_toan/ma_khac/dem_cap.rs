use std::collections::HashMap;

fn dem_cap_n2(a: &[i32], x: i32) -> usize {
    let mut dem = 0;
    for i in 0..a.len() {
        for j in i + 1..a.len() {
            if a[i] + a[j] == x {
                dem += 1;
            }
        }
    }
    dem
}

fn dem_cap_nlogn(a: &[i32], x: i32) -> usize {
    let mut b = a.to_vec();
    b.sort();
    let mut dem = 0;
    for i in 0..b.len() {
        let sau = &b[i + 1..];
        let can = x - b[i];
        dem += sau.partition_point(|&v| v <= can) - sau.partition_point(|&v| v < can);
    }
    dem
}

fn dem_cap_bam(a: &[i32], x: i32) -> usize {
    let mut da_gap: HashMap<i32, usize> = HashMap::new();
    let mut dem = 0;
    for &v in a {
        dem += da_gap.get(&(x - v)).copied().unwrap_or(0);
        *da_gap.entry(v).or_insert(0) += 1;
    }
    dem
}

fn main() {
    let a = [1, 5, 7, -1, 5, 3, 3];
    println!("{} {} {}", dem_cap_n2(&a, 6), dem_cap_nlogn(&a, 6), dem_cap_bam(&a, 6));
}
