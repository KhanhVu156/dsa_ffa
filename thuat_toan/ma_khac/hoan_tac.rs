#[derive(Default)]
struct SoanThao {
    van_ban: String,
    hoan_tac: Vec<String>,
    lam_lai: Vec<String>,
}

impl SoanThao {
    fn luu(&mut self) {
        self.hoan_tac.push(self.van_ban.clone());
        self.lam_lai.clear();
    }

    fn go(&mut self, s: &str) {
        self.luu();
        self.van_ban.push_str(s);
    }

    fn xoa(&mut self, k: usize) {
        self.luu();
        for _ in 0..k {
            self.van_ban.pop();
        }
    }

    fn undo(&mut self) {
        if let Some(cu) = self.hoan_tac.pop() {
            self.lam_lai.push(std::mem::replace(&mut self.van_ban, cu));
        }
    }

    fn redo(&mut self) {
        if let Some(moi) = self.lam_lai.pop() {
            self.hoan_tac.push(std::mem::replace(&mut self.van_ban, moi));
        }
    }
}

fn main() {
    let mut s = SoanThao::default();
    for lenh in ["go xin", "go  chào", "undo", "redo", "xoa 3", "undo"] {
        match lenh.split_once(' ') {
            Some(("go", chu)) => s.go(chu),
            Some((_, k)) => s.xoa(k.parse().unwrap()),
            None if lenh == "undo" => s.undo(),
            None => s.redo(),
        }
        println!("{}", s.van_ban);
    }
}
