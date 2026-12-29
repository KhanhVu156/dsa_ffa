use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let v: Vec<u64> = input.split_whitespace().map(|x| x.parse().unwrap()).collect();
    let [mah, awake_ua, awake_ms, period_ms, sleep_ua] = v[..] else { return };
    let sleeping = sleep_ua * (period_ms - awake_ms);
    let total = awake_ua * awake_ms + sleeping;
    println!("{} {}", mah * 1000 * period_ms / (total * 24), sleeping * 100 / total);
}
