//! Async Rust with Embassy: two tasks and a channel, no RTOS. The CPU sleeps whenever both tasks wait.
#![no_std]
#![no_main]

use embedded_io::Write;
use embassy_executor::Spawner;
use embassy_stm32::exti::{ExtiInput, InterruptHandler};
use embassy_stm32::gpio::{Level, Output, Pull, Speed};
use embassy_stm32::usart::{Config, UartTx};
use embassy_stm32::{bind_interrupts, interrupt};
use embassy_sync::{blocking_mutex::raw::CriticalSectionRawMutex, channel::Channel};
use embassy_time::{Instant, Timer};
use panic_halt as _;

bind_interrupts!(struct Irqs {
    EXTI0 => InterruptHandler<interrupt::typelevel::EXTI0>;
});

static PRESSES: Channel<CriticalSectionRawMutex, u64, 4> = Channel::new();

#[embassy_executor::task]
async fn blink(mut led: Output<'static>) {
    loop {
        led.toggle();
        Timer::after_millis(200).await;
    }
}

#[embassy_executor::task]
async fn watch(mut button: ExtiInput<'static, embassy_stm32::mode::Async>) {
    loop {
        button.wait_for_falling_edge().await; // an interrupt wakes this task
        PRESSES.send(Instant::now().as_millis()).await;
        Timer::after_millis(50).await; // ignore contact bounce
    }
}

#[embassy_executor::main]
async fn main(spawner: Spawner) {
    let p = embassy_stm32::init(Default::default());
    let mut config = Config::default();
    config.baudrate = 115_200;
    let mut uart = UartTx::new_blocking(p.USART1, p.PA9, config).unwrap();
    writeln!(uart, "Embassy is running\r").unwrap();

    spawner.spawn(blink(Output::new(p.PB0, Level::Low, Speed::Low)).unwrap());
    spawner.spawn(watch(ExtiInput::new(p.PA0, p.EXTI0, Pull::Up, Irqs)).unwrap());
    loop {
        let at = PRESSES.receive().await;
        writeln!(uart, "pressed at {at} ms\r").unwrap();
    }
}
