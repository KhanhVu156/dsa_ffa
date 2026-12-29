use std::io;

const RESET: u32 = 0xABFF_FFFF;

struct Reg(u32);

impl Reg {
    fn read(&self) -> u32 {
        self.0
    }

    fn write(&mut self, x: u32) {
        self.0 = x;
    }

    fn modify(&mut self, f: impl FnOnce(u32) -> u32) {
        self.write(f(self.read()));
    }
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let mut moder = Reg(RESET);
    for line in input.lines().skip(1) {
        let p: Vec<&str> = line.split_whitespace().collect();
        if p[0] == "RESET" {
            moder.write(RESET);
        } else {
            let shift = 2 * p[1].parse::<u32>().unwrap();
            let mode = match p[2] {
                "input" => 0b00,
                "output" => 0b01,
                "alternate" => 0b10,
                _ => 0b11,
            };
            moder.modify(|r| r & !(0b11 << shift) | mode << shift);
        }
        println!("{:08X}", moder.read());
    }
}
