use std::io;

fn join<T: ToString>(a: &[T]) -> String {
    a.iter().map(T::to_string).collect::<Vec<_>>().join(" ")
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let n: usize = input.trim().parse().unwrap();
    let mut a = vec![vec![0; n]; n];
    let (mut i, mut j, mut di, mut dj) = (0usize, 0usize, 0isize, 1isize);
    for number in 1..=n * n {
        a[i][j] = number;
        let step = |di, dj| i.checked_add_signed(di).zip(j.checked_add_signed(dj));
        let free = step(di, dj).is_some_and(|(x, y)| x < n && y < n && a[x][y] == 0);
        if !free {
            (di, dj) = (dj, -di);
        } // turn right
        if number < n * n {
            (i, j) = step(di, dj).unwrap();
        }
    }
    for row in a {
        println!("{}", join(&row));
    }
}
