fn chu_trinh_euler(n: usize, canh: &[(usize, usize)]) -> Option<Vec<usize>> {
    let mut ke = vec![vec![]; n];
    for (i, &(u, v)) in canh.iter().enumerate() {
        ke[u].push((v, i));
        ke[v].push((u, i));
    }
    if ke.iter().any(|ds| ds.len() % 2 != 0) {
        return None;
    }
    let mut da_dung = vec![false; canh.len()];
    let (mut st, mut kq) = (vec![canh[0].0], vec![]);
    while let Some(&u) = st.last() {
        match ke[u].pop() {
            Some((_, i)) if da_dung[i] => {}
            Some((v, i)) => {
                da_dung[i] = true;
                st.push(v);
            }
            None => {
                kq.push(u);
                st.pop();
            }
        }
    }
    kq.reverse();
    Some(kq)
}

fn main() {
    let canh = [(0, 1), (1, 2), (2, 0), (0, 3), (3, 4), (4, 0)];
    println!("{:?}", chu_trinh_euler(5, &canh).unwrap());
}
