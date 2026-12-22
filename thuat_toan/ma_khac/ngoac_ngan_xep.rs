fn kiem_tra_ngoac(bieu_thuc: &str) -> bool {
    let mut st = vec![];
    for c in bieu_thuc.chars() {
        let can = match c {
            '(' | '[' | '{' => {
                st.push(c);
                continue;
            }
            ')' => '(',
            ']' => '[',
            '}' => '{',
            _ => continue,
        };
        if st.pop() != Some(can) {
            return false;
        }
    }
    st.is_empty()
}

fn main() {
    for s in ["{[(a+b)*c]-[d/(e-f)]}", "([)]", "((a)"] {
        print!("{} ", kiem_tra_ngoac(s) as u8);
    }
    println!();
}
