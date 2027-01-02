use std::io;

fn digits(s: &str) -> bool {
    !s.is_empty() && s.bytes().all(|c| c.is_ascii_digit())
}

fn read(s: &str, old: bool) -> String {
    if s == "~" || s == "null" {
        return "null".into();
    }
    let lower = s.to_lowercase();
    let shape = s == lower || s == s.to_uppercase() || s[1..] == lower[1..];
    if shape && (["true", "false"].contains(&&*lower) || old && ["yes", "no", "on", "off"].contains(&&*lower))
    {
        return "bool".into();
    }
    let body = s.strip_prefix(['+', '-']).unwrap_or(s);
    let sign = if s.starts_with('-') { -1 } else { 1 };
    if digits(body) {
        let radix = if old && body.len() > 1 && body.starts_with('0') { 8 } else { 10 };
        return i64::from_str_radix(body, radix).map_or("str".into(), |v| format!("int:{}", sign * v));
    }
    match body.split_once('.') {
        Some((a, b)) if digits(a) && digits(b) => "float".into(),
        _ => "str".into(),
    }
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    for s in input.split_whitespace().skip(1) {
        let (a, b) = (read(s, true), read(s, false));
        println!("{a} {b}{}", if a == b { "" } else { " QUOTE IT" });
    }
}
