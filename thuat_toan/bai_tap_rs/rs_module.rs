use std::io;

mod thermostat {
    pub struct Thermostat {
        target: i32,
    }

    impl Thermostat {
        pub fn new(target: i32) -> Self {
            Thermostat { target: target.clamp(5, 30) }
        }

        pub fn change(&mut self, by: i32) {
            self.target = (self.target + by).clamp(5, 30);
        }

        pub fn target(&self) -> i32 {
            self.target
        }
    }
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let mut it = input.split_whitespace();
    let mut t = thermostat::Thermostat::new(it.next().unwrap().parse().unwrap());
    it.next();
    while let (Some(cmd), Some(n)) = (it.next(), it.next()) {
        let n: i32 = n.parse().unwrap();
        t.change(if cmd == "UP" { n } else { -n });
        println!("{}", t.target());
    }
}
