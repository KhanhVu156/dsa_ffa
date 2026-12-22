fn xau_con_chung_dai_nhat(a: &str, b: &str) -> String {
    let (a, b): (Vec<char>, Vec<char>) = (a.chars().collect(), b.chars().collect());
    let (mut best, mut ket) = (0, 0);
    let mut truoc = vec![0; b.len() + 1];
    for i in 1..=a.len() {
        let mut moi = vec![0; b.len() + 1];
        for j in 1..=b.len() {
            if a[i - 1] == b[j - 1] {
                moi[j] = truoc[j - 1] + 1;
                if moi[j] > best {
                    (best, ket) = (moi[j], i);
                }
            }
        }
        truoc = moi;
    }
    a[ket - best..ket].iter().collect()
}

fn main() {
    let x = xau_con_chung_dai_nhat("GeeksforGeeks", "GeeksQuiz");
    println!("{} {}", x.chars().count(), x);
}
