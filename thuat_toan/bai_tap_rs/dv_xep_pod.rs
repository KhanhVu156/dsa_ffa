use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let rows: Vec<Vec<&str>> =
        input.lines().filter(|l| !l.is_empty()).map(|l| l.split_whitespace().collect()).collect();
    let n: usize = rows[0][0].parse().unwrap();
    let num = |s: &str| s.parse::<i64>().unwrap();
    let mut nodes: Vec<(&str, i64, i64, &str)> =
        rows[1..=n].iter().map(|r| (r[0], num(r[1]), num(r[2]), r[3])).collect();
    nodes.sort();
    for pod in &rows[n + 1..] {
        let (cpu, memory) = (num(pod[1]), num(pod[2]));
        let mut best: Option<usize> = None;
        for (i, node) in nodes.iter().enumerate() {
            let fits = node.1 >= cpu
                && node.2 >= memory
                && (node.3 == "-" || pod[3].split(',').any(|t| t == node.3));
            // nodes are sorted by name, so only a strictly better one replaces the current choice
            if fits && best.is_none_or(|b| (node.1, node.2) > (nodes[b].1, nodes[b].2)) {
                best = Some(i);
            }
        }
        match best {
            Some(i) => {
                nodes[i].1 -= cpu;
                nodes[i].2 -= memory;
                println!("{} {}", pod[0], nodes[i].0);
            }
            None => println!("{} Pending", pod[0]),
        }
    }
}
