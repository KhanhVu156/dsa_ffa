use std::collections::VecDeque;
use std::future::Future;
use std::io;
use std::pin::Pin;
use std::task::{Context, Poll, Waker};

// Ready on the k-th poll.
struct Countdown(u32);

impl Future for Countdown {
    type Output = ();

    fn poll(mut self: Pin<&mut Self>, _cx: &mut Context) -> Poll<()> {
        todo!()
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
    // Poll the first task until the queue is empty.
}
