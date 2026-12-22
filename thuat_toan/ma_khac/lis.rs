fn lis_n2(a: &[i32]) -> Vec<i32> {
    let n = a.len();
    let (mut f, mut tu) = (vec![1; n], vec![None; n]);
    let mut k = 0;
    for i in 0..n {
        for j in 0..i {
            if a[j] < a[i] && f[j] + 1 > f[i] {
                f[i] = f[j] + 1;
                tu[i] = Some(j);
            }
        }
        if f[i] > f[k] {
            k = i;
        }
    }
    let mut day = vec![a[k]];
    while let Some(j) = tu[k] {
        day.push(a[j]);
        k = j;
    }
    day.reverse();
    day
}

fn lis_nlogn(a: &[i32]) -> usize {
    let mut duoi: Vec<i32> = vec![];
    for &v in a {
        let i = duoi.partition_point(|&d| d < v);
        if i == duoi.len() {
            duoi.push(v);
        } else {
            duoi[i] = v;
        }
    }
    duoi.len()
}

fn main() {
    let a = [3, 10, 2, 1, 20, 4, 6, 21, 8];
    let day = lis_n2(&a);
    println!("{}\n{:?}\n{}", day.len(), day, lis_nlogn(&a));
}
