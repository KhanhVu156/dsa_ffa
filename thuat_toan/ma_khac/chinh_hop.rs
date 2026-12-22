fn so_chinh_hop(n: u64, k: u64) -> u64 {
    (n - k + 1..=n).product()
}

fn thu(x: &mut Vec<usize>, used: &mut [bool], k: usize) {
    if x.len() == k {
        println!("{:?}", x);
        return;
    }
    for v in 1..used.len() {
        if !used[v] {
            x.push(v);
            used[v] = true;
            thu(x, used, k);
            used[v] = false;
            x.pop();
        }
    }
}

fn main() {
    let (n, k) = (3, 2);
    println!("{}", so_chinh_hop(n as u64, k as u64));
    thu(&mut vec![], &mut vec![false; n + 1], k);
}
