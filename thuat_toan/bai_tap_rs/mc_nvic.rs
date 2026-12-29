use std::io;

struct Irq {
    arrives: u32,
    priority: u32,
    left: u32,
    start: Option<u32>,
    end: u32,
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let v: Vec<u32> = input.split_whitespace().skip(1).map(|x| x.parse().unwrap()).collect();
    let mut irqs: Vec<Irq> = v
        .chunks_exact(3)
        .map(|p| Irq { arrives: p[0], priority: p[1], left: p[2], start: None, end: 0 })
        .collect();
    let mut active: Vec<usize> = Vec::new(); // the running interrupt is on top
    let mut now = 0;
    while irqs.iter().any(|i| i.left > 0) {
        let waiting = (0..irqs.len()).filter(|&i| irqs[i].arrives <= now && irqs[i].start.is_none());
        if let Some(i) = waiting.min_by_key(|&i| (irqs[i].priority, i)) {
            if active.last().is_none_or(|&top| irqs[i].priority < irqs[top].priority) {
                active.push(i);
                irqs[i].start = Some(now);
            }
        }
        now += 1;
        if let Some(&top) = active.last() {
            irqs[top].left -= 1;
            if irqs[top].left == 0 {
                irqs[top].end = now;
                active.pop();
            }
        }
    }
    for i in irqs {
        println!("{} {}", i.start.unwrap(), i.end);
    }
}
