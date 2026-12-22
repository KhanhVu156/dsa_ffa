fn thu(bat_dau: u32, con_lai: u32, n: u32, x: &mut Vec<u32>, ket_qua: &mut Vec<Vec<u32>>) {
    if con_lai == 0 {
        ket_qua.push(x.clone());
        return;
    }
    for v in bat_dau..=n.min(con_lai) {
        x.push(v);
        thu(v + 1, con_lai - v, n, x, ket_qua);
        x.pop();
    }
}

fn main() {
    let mut ket_qua = vec![];
    thu(1, 15, 10, &mut vec![], &mut ket_qua);
    println!("{}", ket_qua.len());
    for t in &ket_qua {
        println!("{:?}", t);
    }
}
