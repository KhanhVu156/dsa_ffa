use std::cell::RefCell;
use std::collections::BTreeMap;
use std::io;
use std::rc::Rc;

struct Wallet {
    coins: u64,
}

impl Drop for Wallet {
    fn drop(&mut self) {
        println!("FREE {}", self.coins);
    }
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let mut users: BTreeMap<&str, Rc<RefCell<Wallet>>> = BTreeMap::new();
    for line in input.lines().skip(1) {
        let p: Vec<&str> = line.split_whitespace().collect();
        match p[0] {
            "NEW" => todo!(),
            "SHARE" => todo!(),
            "PAY" => todo!(),
            _ => todo!(),
        }
    }
    for (name, wallet) in &users {
        println!("{name} {} {}", wallet.borrow().coins, Rc::strong_count(wallet));
    }
    // The program ends here; do not print FREE for wallets still in use.
    std::mem::forget(users);
}
