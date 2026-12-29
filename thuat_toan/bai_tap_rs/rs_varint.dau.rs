use std::io;

enum Error {
    Truncated,
    Overflow,
}

// Ok(None): the stream ended between two numbers.
fn decode(bytes: &mut impl Iterator<Item = u8>) -> Result<Option<u32>, Error> {
    todo!()
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let mut bytes = input.split_whitespace().map(|x| u8::from_str_radix(x, 16).unwrap());
    loop {
        match decode(&mut bytes) {
            Ok(Some(x)) => println!("{x}"),
            Ok(None) => return,
            Err(Error::Truncated) => return println!("TRUNCATED"),
            Err(Error::Overflow) => return println!("OVERFLOW"),
        }
    }
}
