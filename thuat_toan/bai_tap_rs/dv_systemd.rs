use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let v: Vec<i64> = input.split_whitespace().map(|x| x.parse().unwrap()).collect();
    let (interval, burst, delay) = (v[0], v[1] as usize, v[2]);
    let mut starts: Vec<i64> = Vec::new();
    let mut t = 0;
    for life in v[3..].iter().chain(&[0]) {
        if starts.iter().filter(|&&s| s > t - interval).count() >= burst {
            println!("{t} FAILED");
            return;
        }
        println!("{t} START");
        starts.push(t);
        t += life + delay;
    }
}
