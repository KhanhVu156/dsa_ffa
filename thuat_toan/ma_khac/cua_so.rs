use std::collections::VecDeque;

fn max_cua_so_truot(a: &[i32], k: usize) -> Vec<i32> {
    let (mut dq, mut kq) = (VecDeque::new(), vec![]);
    for i in 0..a.len() {
        while dq.back().is_some_and(|&j: &usize| a[j] <= a[i]) {
            dq.pop_back();
        }
        dq.push_back(i);
        if dq[0] + k <= i {
            dq.pop_front();
        }
        if i + 1 >= k {
            kq.push(a[dq[0]]);
        }
    }
    kq
}

fn phan_tu_lon_hon_ke_tiep(a: &[i32]) -> Vec<i32> {
    let (mut kq, mut st) = (vec![-1; a.len()], Vec::<usize>::new());
    for i in 0..a.len() {
        while st.last().is_some_and(|&j| a[j] < a[i]) {
            kq[st.pop().unwrap()] = a[i];
        }
        st.push(i);
    }
    kq
}

fn main() {
    let a = [1, 3, -1, -3, 5, 3, 6, 7];
    println!("{:?}\n{:?}", max_cua_so_truot(&a, 3), phan_tu_lon_hon_ke_tiep(&a));
}
