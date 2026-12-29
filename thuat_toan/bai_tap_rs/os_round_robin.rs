use std::collections::VecDeque;
use std::io;

fn join<T: ToString>(a: &[T]) -> String {
    a.iter().map(T::to_string).collect::<Vec<_>>().join(" ")
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let v: Vec<u64> = input.split_whitespace().map(|x| x.parse().unwrap()).collect();
    let (n, slice) = (v[0] as usize, v[1]);
    let jobs: Vec<(u64, u64)> = v[2..].chunks_exact(2).map(|p| (p[0], p[1])).collect();
    let mut order: Vec<usize> = (0..n).collect();
    order.sort_by_key(|&i| jobs[i].0);
    let mut arrivals = order.into_iter().peekable();
    let (mut left, mut done) = (jobs.iter().map(|j| j.1).collect::<Vec<_>>(), vec![0; n]);
    let (mut queue, mut now) = (VecDeque::new(), 0);
    loop {
        if queue.is_empty() {
            match arrivals.peek() {
                Some(&i) => now = now.max(jobs[i].0),
                None => break,
            }
        }
        while let Some(i) = arrivals.next_if(|&i| jobs[i].0 <= now) {
            queue.push_back(i);
        }
        let i = queue.pop_front().unwrap();
        let run = slice.min(left[i]);
        now += run;
        left[i] -= run;
        while let Some(j) = arrivals.next_if(|&j| jobs[j].0 <= now) {
            queue.push_back(j);
        }
        if left[i] > 0 {
            queue.push_back(i);
        } else {
            done[i] = now;
        }
    }
    println!("{}", join(&done));
}
