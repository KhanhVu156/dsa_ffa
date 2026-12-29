use std::io;

fn layout(sizes: &[usize]) -> (Vec<String>, usize) {
    let (mut offsets, mut end) = (Vec::new(), 0usize);
    for size in sizes {
        end = end.next_multiple_of(*size);
        offsets.push(end.to_string());
        end += size;
    }
    (offsets, end.next_multiple_of(*sizes.iter().max().unwrap()))
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let mut sizes: Vec<usize> =
        input.split_whitespace().map(|t| t[1..].parse::<usize>().unwrap() / 8).collect();
    let (offsets, total) = layout(&sizes);
    sizes.sort_unstable_by(|a, b| b.cmp(a));
    println!("{}\n{total} {}", offsets.join(" "), layout(&sizes).1);
}
