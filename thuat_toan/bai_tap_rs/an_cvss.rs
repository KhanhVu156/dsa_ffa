use std::collections::HashMap;
use std::io;

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let m: HashMap<&str, &str> = input.trim().split('/').skip(1).filter_map(|x| x.split_once(':')).collect();
    let changed = m["S"] == "C";
    let av = match m["AV"] {
        "N" => 0.85,
        "A" => 0.62,
        "L" => 0.55,
        _ => 0.2,
    };
    let ac = if m["AC"] == "L" { 0.77 } else { 0.44 };
    let pr = match (m["PR"], changed) {
        ("N", _) => 0.85,
        ("L", true) => 0.68,
        ("L", false) => 0.62,
        (_, true) => 0.5,
        (_, false) => 0.27,
    };
    let ui = if m["UI"] == "N" { 0.85 } else { 0.62 };
    let safe: f64 = ["C", "I", "A"]
        .iter()
        .map(|k| match m[k] {
            "H" => 1.0 - 0.56,
            "L" => 1.0 - 0.22,
            _ => 1.0,
        })
        .product();
    let iss = 1.0 - safe;
    let impact = if changed { 7.52 * (iss - 0.029) - 3.25 * (iss - 0.02).powi(15) } else { 6.42 * iss };
    // The score in tenths, rounded up as the standard says.
    let tenths = if impact > 0.0 {
        let x = (impact + 8.22 * av * ac * pr * ui) * if changed { 1.08 } else { 1.0 };
        ((x.min(10.0) * 100_000.0).round() as u32).div_ceil(10_000)
    } else {
        0
    };
    let level = match tenths {
        0 => "NONE",
        1..=39 => "LOW",
        40..=69 => "MEDIUM",
        70..=89 => "HIGH",
        _ => "CRITICAL",
    };
    println!("{}.{} {level}", tenths / 10, tenths % 10);
}
