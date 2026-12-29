use std::io;

trait Bus {
    type Error;
    fn write_read(&mut self, addr: u8, out: &[u8], buf: &mut [u8]) -> Result<(), Self::Error>;
}

struct Tmp102<B> {
    bus: B,
    addr: u8,
}

impl<B: Bus> Tmp102<B> {
    fn read(&mut self) -> Result<f32, B::Error> {
        let mut buf = [0; 2];
        self.bus.write_read(self.addr, &[0x00], &mut buf)?;
        Ok((i16::from_be_bytes(buf) >> 4) as f32 * 0.0625)
    }
}

struct Nack;

struct FakeBus {
    addr: u8,
    reg0: [u8; 2],
}

impl Bus for FakeBus {
    type Error = Nack;

    fn write_read(&mut self, addr: u8, out: &[u8], buf: &mut [u8]) -> Result<(), Nack> {
        if addr != self.addr || out != [0x00] {
            return Err(Nack);
        }
        buf.copy_from_slice(&self.reg0);
        Ok(())
    }
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let mut it = input.split_whitespace();
    let hex = |x: &str| u8::from_str_radix(x, 16).unwrap();
    let real = hex(it.next().unwrap());
    it.next();
    while let (Some(addr), Some(hi), Some(lo)) = (it.next(), it.next(), it.next()) {
        let bus = FakeBus { addr: real, reg0: [hex(hi), hex(lo)] };
        let mut sensor = Tmp102 { bus, addr: hex(addr) };
        match sensor.read() {
            Ok(t) => println!("{t:.4}"),
            Err(Nack) => println!("NACK"),
        }
    }
}
