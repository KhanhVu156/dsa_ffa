use std::collections::VecDeque;
use std::future::Future;
use std::io;
use std::pin::Pin;
use std::task::{Context, Poll, Waker};

struct Countdown(u32);

impl Future for Countdown {
    type Output = ();

    fn poll(mut self: Pin<&mut Self>, _cx: &mut Context) -> Poll<()> {
        self.0 -= 1;
        if self.0 == 0 { Poll::Ready(()) } else { Poll::Pending }
    }
}

async fn job(k: u32) {
    Countdown(k).await;
}

fn main() {
    let input = io::read_to_string(io::stdin()).unwrap();
    let mut queue: VecDeque<(&str, Pin<Box<dyn Future<Output = ()>>>)> = VecDeque::new();
    for line in input.lines().skip(1) {
        if let Some((name, k)) = line.split_once(' ') {
            queue.push_back((name, Box::pin(job(k.trim().parse().unwrap()))));
        }
    }
    let mut cx = Context::from_waker(Waker::noop());
    let mut polls = 0;
    while let Some((name, mut task)) = queue.pop_front() {
        polls += 1;
        match task.as_mut().poll(&mut cx) {
            Poll::Ready(()) => println!("{name} {polls}"),
            Poll::Pending => queue.push_back((name, task)),
        }
    }
}
