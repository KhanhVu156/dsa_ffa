use std::cmp::Reverse;
use std::collections::BinaryHeap;

fn sap_xep_topo_kahn(ke: &[Vec<usize>]) -> Vec<usize> {
    let mut bac_vao = vec![0; ke.len()];
    for &v in ke.iter().flatten() {
        bac_vao[v] += 1;
    }
    let mut pq: BinaryHeap<_> = (0..ke.len()).filter(|&u| bac_vao[u] == 0).map(Reverse).collect();
    let mut thu_tu = vec![];
    while let Some(Reverse(u)) = pq.pop() {
        thu_tu.push(u);
        for &v in &ke[u] {
            bac_vao[v] -= 1;
            if bac_vao[v] == 0 {
                pq.push(Reverse(v));
            }
        }
    }
    thu_tu
}

struct Tarjan<'a> {
    ke: &'a [Vec<usize>],
    chi_so: Vec<Option<usize>>,
    low: Vec<usize>,
    tren_st: Vec<bool>,
    st: Vec<usize>,
    dem: usize,
    thanh_phan: Vec<Vec<usize>>,
}

impl Tarjan<'_> {
    fn di(&mut self, u: usize) {
        self.chi_so[u] = Some(self.dem);
        self.low[u] = self.dem;
        self.dem += 1;
        self.st.push(u);
        self.tren_st[u] = true;
        for &v in &self.ke[u] {
            match self.chi_so[v] {
                None => {
                    self.di(v);
                    self.low[u] = self.low[u].min(self.low[v]);
                }
                Some(i) if self.tren_st[v] => self.low[u] = self.low[u].min(i),
                _ => {}
            }
        }
        if Some(self.low[u]) == self.chi_so[u] {
            let vi_tri = self.st.iter().position(|&x| x == u).unwrap();
            let tp = self.st.split_off(vi_tri);
            for &x in &tp {
                self.tren_st[x] = false;
            }
            self.thanh_phan.push(tp);
        }
    }
}

fn main() {
    let ke = [vec![], vec![], vec![3], vec![1], vec![0, 1], vec![0, 2]];
    println!("{:?}", sap_xep_topo_kahn(&ke));

    let n = ke.len();
    let mut t = Tarjan {
        ke: &ke,
        chi_so: vec![None; n],
        low: vec![0; n],
        tren_st: vec![false; n],
        st: vec![],
        dem: 0,
        thanh_phan: vec![],
    };
    for u in 0..n {
        if t.chi_so[u].is_none() {
            t.di(u);
        }
    }
    println!("{}", t.thanh_phan.len());
}
