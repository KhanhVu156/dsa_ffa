use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let mut lines = input.lines();
    let size: usize = lines.next().unwrap().split(' ').next().unwrap().parse().unwrap();
    let mut data = vec![0; size];
    // The counters run freely; size is a power of two, so & replaces %.
    let (mut head, mut tail, mut lost) = (0usize, 0usize, 0);
    for line in lines {
        if let Some(x) = line.strip_prefix("W ") {
            if tail.wrapping_sub(head) == size {
                lost += 1;
            } else {
                data[tail & (size - 1)] = x.trim().parse::<i64>().unwrap();
                tail = tail.wrapping_add(1);
            }
        } else if head == tail {
            println!("EMPTY");
        } else {
            println!("{}", data[head & (size - 1)]);
            head = head.wrapping_add(1);
        }
    }
    println!("LOST {lost}");
}
