use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let (scl, sda) = input.split_once('\n').unwrap();
    let samples: Vec<(bool, bool)> =
        scl.bytes().zip(sda.bytes()).map(|(c, d)| (c == b'1', d == b'1')).collect();
    let (mut count, mut byte) = (0, 0u8);
    for w in samples.windows(2) {
        let ((clock_before, data_before), (clock, data)) = (w[0], w[1]);
        if clock_before && clock && data != data_before {
            println!("{}", if data { "STOP" } else { "START" });
            (count, byte) = (0, 0);
        } else if !clock_before && clock {
            if count == 8 {
                println!("{byte:02X} {}", if data { "NACK" } else { "ACK" });
                (count, byte) = (0, 0);
            } else {
                byte = byte << 1 | data as u8;
                count += 1;
            }
        }
    }
}
