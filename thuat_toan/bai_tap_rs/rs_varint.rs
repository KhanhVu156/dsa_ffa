use std::io;

enum Error {
    Truncated,
    Overflow,
}

// Ok(None): the stream ended between two numbers.
fn decode(bytes: &mut impl Iterator<Item = u8>) -> Result<Option<u32>, Error> {
    let mut x = 0;
    for i in 0..5 {
        let Some(b) = bytes.next() else {
            return if i == 0 { Ok(None) } else { Err(Error::Truncated) };
        };
        if i == 4 && b > 0x0F {
            return Err(Error::Overflow);
        }
        x |= u32::from(b & 0x7F) << (7 * i);
        if b & 0x80 == 0 {
            break;
        }
    }
    Ok(Some(x))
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
