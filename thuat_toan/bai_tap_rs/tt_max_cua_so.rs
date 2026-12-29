use std::collections::VecDeque;
use std::io;

fn join<T: ToString>(a: &[T]) -> String {
    a.iter().map(T::to_string).collect::<Vec<_>>().join(" ")
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let v: Vec<i64> = input.split_whitespace().map(|x| x.parse().unwrap()).collect();
    let (k, a) = (v[1] as usize, &v[2..]);
    let mut queue: VecDeque<usize> = VecDeque::new(); // indices, values falling
    let mut out = Vec::new();
    for (i, x) in a.iter().enumerate() {
        while queue.pop_back_if(|j| a[*j] <= *x).is_some() {}
        queue.push_back(i);
        if queue[0] + k == i {
            queue.pop_front();
        }
        if i + 1 >= k {
            out.push(a[queue[0]]);
        }
    }
    println!("{}", join(&out));
}
