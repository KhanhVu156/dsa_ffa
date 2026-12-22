fn thu(con_lai: u32, toi_da: u32, x: &mut Vec<u32>) {
    if con_lai == 0 {
        println!("{:?}", x);
        return;
    }
    for v in (1..=con_lai.min(toi_da)).rev() {
        x.push(v);
        thu(con_lai - v, v, x);
        x.pop();
    }
}

fn main() {
    thu(6, 6, &mut vec![]);
}
