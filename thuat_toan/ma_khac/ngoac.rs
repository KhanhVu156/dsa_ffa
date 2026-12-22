fn thu(x: &mut String, mo: usize, dong: usize, m: usize) {
    if mo == m && dong == m {
        println!("{}", x);
        return;
    }
    if mo < m {
        x.push('(');
        thu(x, mo + 1, dong, m);
        x.pop();
    }
    if dong < mo {
        x.push(')');
        thu(x, mo, dong + 1, m);
        x.pop();
    }
}

fn main() {
    thu(&mut String::new(), 0, 0, 3);
}
