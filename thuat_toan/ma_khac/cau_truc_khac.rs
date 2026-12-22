#[derive(Default)]
struct MinStack {
    a: Vec<(i32, i32)>,
}

impl MinStack {
    fn push(&mut self, x: i32) {
        let nho_nhat = self.a.last().map_or(x, |&(_, m)| m.min(x));
        self.a.push((x, nho_nhat));
    }

    fn pop(&mut self) -> Option<i32> {
        self.a.pop().map(|(x, _)| x)
    }

    fn lay_min(&self) -> Option<i32> {
        self.a.last().map(|&(_, m)| m)
    }
}

#[derive(Default)]
struct HangDoiHaiNganXep {
    vao: Vec<i32>,
    ra: Vec<i32>,
}

impl HangDoiHaiNganXep {
    fn them(&mut self, x: i32) {
        self.vao.push(x);
    }

    fn lay(&mut self) -> Option<i32> {
        if self.ra.is_empty() {
            while let Some(x) = self.vao.pop() {
                self.ra.push(x);
            }
        }
        self.ra.pop()
    }
}

fn doi_xung(s: &str) -> bool {
    let t: Vec<char> = s.to_lowercase().chars().filter(|c| *c != ' ').collect();
    let mut st = t[..t.len() / 2].to_vec();
    t[t.len().div_ceil(2)..].iter().all(|&c| st.pop() == Some(c))
}

fn main() {
    let mut m = MinStack::default();
    m.push(5);
    m.push(1);
    print!("{} ", m.lay_min().unwrap());
    m.pop();
    println!("{}", m.lay_min().unwrap());

    let mut q = HangDoiHaiNganXep::default();
    for x in [1, 2, 3] {
        q.them(x);
    }
    while let Some(x) = q.lay() {
        print!("{} ", x);
    }
    println!("\n{}", doi_xung("Able was I ere I saw Elba") as u8);
}
