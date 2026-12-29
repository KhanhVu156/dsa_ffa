use std::io;
use std::marker::PhantomData;

struct Input;
struct Output;

struct Pin<Mode> {
    number: usize,
    level: bool,
    mode: PhantomData<Mode>,
}

impl Pin<Input> {
    fn is_high(&self) -> bool {
        self.level
    }

    fn into_output(self) -> Pin<Output> {
        Pin { number: self.number, level: self.level, mode: PhantomData }
    }
}

impl Pin<Output> {
    fn set_high(&mut self) {
        self.level = true;
    }

    fn set_low(&mut self) {
        self.level = false;
    }
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    for (number, x) in input.split_whitespace().skip(1).enumerate() {
        let mut pin = Pin::<Input> { number, level: x == "1", mode: PhantomData };
        if pin.is_high() {
            pin.set_low();
        } else {
            pin.set_high();
        }
        println!("{} {}", pin.number, if pin.level { "HIGH" } else { "LOW" });
    }
}
