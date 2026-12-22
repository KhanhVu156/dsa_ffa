type Viec = (char, u32, u32, u32);

fn lap_lich(viec: &[Viec]) -> (u32, Vec<char>, Vec<u32>) {
    let mut v = viec.to_vec();
    v.sort_by_key(|x| x.2);
    let mut acc: Vec<u32> = v.iter().map(|x| x.3).collect();
    let mut truoc = vec![None; v.len()];
    for i in 1..v.len() {
        for j in 0..i {
            if v[j].2 <= v[i].1 && acc[j] + v[i].3 > acc[i] {
                acc[i] = acc[j] + v[i].3;
                truoc[i] = Some(j);
            }
        }
    }
    let tot = *acc.iter().max().unwrap();
    let mut chon = vec![];
    let mut i = acc.iter().position(|&x| x == tot);
    while let Some(k) = i {
        chon.push(v[k].0);
        i = truoc[k];
    }
    chon.reverse();
    (tot, chon, acc)
}

fn lap_lich_nlogn(viec: &[Viec]) -> u32 {
    let mut v = viec.to_vec();
    v.sort_by_key(|x| x.2);
    let mut f = vec![0];
    for i in 0..v.len() {
        let k = v[..i].partition_point(|x| x.2 <= v[i].1);
        f.push(f[i].max(v[i].3 + f[k]));
    }
    f[v.len()]
}

fn main() {
    let viec = [('A', 2, 5, 6), ('B', 6, 7, 4), ('C', 7, 9, 2), ('D', 1, 3, 5), ('E', 5, 8, 11), ('F', 4, 6, 5)];
    let (tot, chon, acc) = lap_lich(&viec);
    println!("{}", tot);
    for ten in chon {
        print!("{} ", ten);
    }
    println!();

    let mut ten = viec.to_vec();
    ten.sort_by_key(|x| x.2);
    for (x, loi) in ten.iter().zip(acc) {
        println!("{} {}", x.0, loi);
    }
    println!("{}", lap_lich_nlogn(&viec));
}
