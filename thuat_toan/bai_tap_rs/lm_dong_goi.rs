use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let mut lines = input.lines();
    let head: Vec<i64> = lines.next().unwrap().split_whitespace().map(|x| x.parse().unwrap()).collect();
    let items: Vec<Vec<&str>> =
        lines.take(head[2] as usize).map(|l| l.split_whitespace().collect()).collect();
    let size = |i: usize| items[i][2].parse::<i64>().unwrap();
    let of = |kind: &str| (0..items.len()).filter(|&i| items[i][1] == kind).collect::<Vec<_>>();
    let mut chosen = of("system");
    let mut left = head[0] - head[1] - chosen.iter().map(|&i| size(i)).sum::<i64>();
    if left < 0 {
        println!("OVERFLOW");
        return;
    }
    let mut docs = of("doc");
    docs.sort_by_key(|&i| -items[i][3].parse::<i64>().unwrap());
    for i in docs {
        if size(i) <= left {
            left -= size(i);
            chosen.push(i);
        }
    }
    for i in of("chat").into_iter().rev() {
        if size(i) > left {
            break;
        }
        left -= size(i);
        chosen.push(i);
    }
    chosen.sort();
    println!("{}\n{left}", chosen.iter().map(|&i| items[i][0]).collect::<Vec<_>>().join(" "));
}
