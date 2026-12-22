fn main() {
    let n = 8;
    let canh = [(0, 1), (0, 2), (1, 3), (1, 4), (2, 5), (3, 6), (4, 6), (5, 6), (5, 7), (6, 7)];
    let mut ke = vec![vec![]; n];
    let mut a = vec![vec![0; n]; n];
    for (u, v) in canh {
        ke[u].push(v);
        ke[v].push(u);
        a[u][v] = 1;
        a[v][u] = 1;
    }
    for ds in &mut ke {
        ds.sort();
        println!("{:?}", ds);
    }
    for hang in &a {
        println!("{:?}", hang);
    }
}
