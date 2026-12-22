fn uu_tien(c: &str) -> u8 {
    match c {
        "^" => 3,
        "*" | "/" => 2,
        "+" | "-" => 1,
        _ => 0,
    }
}

fn trung_to_sang_hau_to<'a>(token: &[&'a str]) -> Vec<&'a str> {
    let (mut ra, mut st): (Vec<&str>, Vec<&str>) = (vec![], vec![]);
    for &c in token {
        match c {
            "(" => st.push(c),
            ")" => {
                while let Some(t) = st.pop() {
                    if t == "(" {
                        break;
                    }
                    ra.push(t);
                }
            }
            _ if uu_tien(c) == 0 => ra.push(c),
            _ => {
                while let Some(&t) = st.last() {
                    if uu_tien(t) > uu_tien(c) || (uu_tien(t) == uu_tien(c) && c != "^") {
                        ra.push(t);
                        st.pop();
                    } else {
                        break;
                    }
                }
                st.push(c);
            }
        }
    }
    while let Some(t) = st.pop() {
        ra.push(t);
    }
    ra
}

fn tinh_hau_to(hau_to: &[&str]) -> i64 {
    let mut st: Vec<i64> = vec![];
    for t in hau_to {
        if let Ok(so) = t.parse() {
            st.push(so);
            continue;
        }
        let b = st.pop().unwrap();
        let a = st.pop().unwrap();
        st.push(match *t {
            "+" => a + b,
            "-" => a - b,
            "*" => a * b,
            "/" => a / b,
            _ => a.pow(b as u32),
        });
    }
    st[0]
}

fn main() {
    let token: Vec<&str> = "3 + 4 * 2 - ( 1 + 1 )".split_whitespace().collect();
    let hau_to = trung_to_sang_hau_to(&token);
    println!("{}\n{}", hau_to.join(" "), tinh_hau_to(&hau_to));
}
