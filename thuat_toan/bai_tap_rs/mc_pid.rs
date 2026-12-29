use std::io;

struct Pid {
    kp: i64,
    ki: i64,
    kd: i64,
    sum: i64,
    previous: i64,
}

impl Pid {
    fn step(&mut self, error: i64) -> i64 {
        let raw = (self.kp * error + self.ki * self.sum + self.kd * (error - self.previous)) >> 8;
        let out = raw.clamp(0, 255);
        if out == raw {
            self.sum += error; // no wind-up while the output is clamped
        }
        self.previous = error;
        out
    }
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let v: Vec<i64> = input.split_whitespace().map(|x| x.parse().unwrap()).collect();
    let mut pid = Pid { kp: v[0], ki: v[1], kd: v[2], sum: 0, previous: 0 };
    for measured in &v[5..] {
        print!("{} ", pid.step(v[3] - measured));
    }
    println!("\n{}", pid.sum);
}
