use std::io;

fn join<T: ToString>(a: &[T]) -> String {
    a.iter().map(T::to_string).collect::<Vec<_>>().join(" ")
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let v: Vec<usize> = input.split_whitespace().map(|x| x.parse().unwrap()).collect();
    let mut next = vec![Vec::new(); v[0]];
    for e in v[2..].chunks_exact(2) {
        next[e[0] - 1].push(e[1] - 1);
        next[e[1] - 1].push(e[0] - 1);
    }
    let mut team = vec![0; v[0]];
    for start in 0..v[0] {
        if team[start] != 0 {
            continue;
        }
        team[start] = 1;
        let mut stack = vec![start];
        while let Some(u) = stack.pop() {
            for &w in &next[u] {
                if team[w] == 0 {
                    team[w] = 3 - team[u];
                    stack.push(w);
                } else if team[w] == team[u] {
                    return println!("KHONG");
                }
            }
        }
    }
    println!("{}", join(&team));
}
