use std::collections::VecDeque;

fn dfs(ke: &[Vec<usize>], s: usize) -> Vec<usize> {
    let (mut tham, mut thu_tu, mut st) = (vec![false; ke.len()], vec![], vec![s]);
    while let Some(u) = st.pop() {
        if tham[u] {
            continue;
        }
        tham[u] = true;
        thu_tu.push(u);
        st.extend(ke[u].iter().rev().filter(|&&v| !tham[v]));
    }
    thu_tu
}

fn bfs(ke: &[Vec<usize>], s: usize) -> (Vec<usize>, Vec<i32>) {
    let (mut d, mut thu_tu, mut q) = (vec![-1; ke.len()], vec![], VecDeque::from([s]));
    d[s] = 0;
    while let Some(u) = q.pop_front() {
        thu_tu.push(u);
        for &v in &ke[u] {
            if d[v] == -1 {
                d[v] = d[u] + 1;
                q.push_back(v);
            }
        }
    }
    (thu_tu, d)
}

fn main() {
    let ke = [
        vec![1, 2],
        vec![0, 3, 4],
        vec![0, 5],
        vec![1, 6],
        vec![1, 6],
        vec![2, 6, 7],
        vec![3, 4, 5, 7],
        vec![5, 6],
    ];
    let (thu_tu, d) = bfs(&ke, 0);
    println!("{:?}\n{:?}\n{:?}", dfs(&ke, 0), thu_tu, d);
}
