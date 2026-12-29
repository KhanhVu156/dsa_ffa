use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let mut it = input.split_whitespace().map(|x| x.parse::<f64>().unwrap());
    let (t, p) = (it.next().unwrap(), it.next().unwrap());
    let logits: Vec<f64> = it.collect();
    let mut order: Vec<usize> = (0..logits.len()).collect();
    order.sort_by(|&a, &b| logits[b].total_cmp(&logits[a]));
    let top = logits[order[0]];
    let mut kept = vec![];
    if t == 0.0 {
        kept.push((order[0], 1.0));
    } else {
        let e: Vec<f64> = logits.iter().map(|x| ((x - top) / t).exp()).collect();
        let total: f64 = e.iter().sum();
        let mut seen = 0.0;
        for i in order {
            kept.push((i, e[i] / total));
            seen += e[i] / total;
            if seen >= p {
                break;
            }
        }
    }
    let s: f64 = kept.iter().map(|k| k.1).sum();
    for (i, q) in kept {
        println!("{i} {:.4}", q / s);
    }
}
