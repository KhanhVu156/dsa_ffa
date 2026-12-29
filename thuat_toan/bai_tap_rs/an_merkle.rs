use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let v: Vec<u64> = input.split_whitespace().map(|x| x.parse().unwrap()).collect();
    let mut i = v[1] as usize - 1;
    let mut layer = v[2..].to_vec();
    let mut proof = Vec::new();
    while layer.len() > 1 {
        if layer.len() % 2 == 1 {
            layer.push(layer[layer.len() - 1]);
        }
        proof.push(format!("{}{}", layer[i ^ 1], if i % 2 == 1 { 'L' } else { 'R' }));
        layer = layer.chunks_exact(2).map(|p| (31 * p[0] + 17 * p[1] + 7) % 1_000_003).collect();
        i /= 2;
    }
    println!("{}", layer[0]);
    println!("{}", if proof.is_empty() { "-".into() } else { proof.join(" ") });
}
