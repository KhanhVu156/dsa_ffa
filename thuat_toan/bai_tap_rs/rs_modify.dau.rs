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
        todo!()
    }
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let mut moder = Reg(RESET);
    for line in input.lines().skip(1) {
        // moder.modify(|r| ...);
        println!("{:08X}", moder.read());
    }
}
