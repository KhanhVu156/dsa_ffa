const VO_CUC: i32 = i32::MAX / 2;
type Cung = (usize, usize, i32);

fn bellman_ford(n: usize, canh: &[Cung], s: usize) -> Option<Vec<i32>> {
    let mut d = vec![VO_CUC; n];
    d[s] = 0;
    for _ in 0..n {
        let mut doi = false;
        for &(u, v, w) in canh {
            if d[u] < VO_CUC && d[u] + w < d[v] {
                d[v] = d[u] + w;
                doi = true;
            }
        }
        if !doi {
            return Some(d);
        }
    }
    None
}

fn floyd_warshall(n: usize, canh: &[Cung]) -> Vec<Vec<i32>> {
    let mut d = vec![vec![VO_CUC; n]; n];
    for i in 0..n {
        d[i][i] = 0;
    }
    for &(u, v, w) in canh {
        d[u][v] = d[u][v].min(w);
    }
    for k in 0..n {
        for i in 0..n {
            for j in 0..n {
                if d[i][k] < VO_CUC && d[k][j] < VO_CUC {
                    d[i][j] = d[i][j].min(d[i][k] + d[k][j]);
                }
            }
        }
    }
    d
}

fn main() {
    let canh = [
        (0, 1, 6), (0, 2, 7), (1, 2, 8), (1, 3, 5), (1, 4, -4),
        (2, 3, -3), (2, 4, 9), (3, 1, -2), (4, 0, 2), (4, 3, 7),
    ];
    println!("{:?}", bellman_ford(5, &canh, 0).unwrap());
    for hang in floyd_warshall(5, &canh) {
        println!("{:?}", hang);
    }
}
