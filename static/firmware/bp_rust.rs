//! Embedded Rust with a blocking HAL: button in, LED out, text over USART1.
#![no_std]
#![no_main]

use core::fmt::Write;
use cortex_m_rt::entry;
use panic_halt as _;
use stm32f1xx_hal::{pac, prelude::*, serial::Config};

#[entry]
fn main() -> ! {
    // take() returns the peripherals once: two owners of one register block cannot exist
    let dp = pac::Peripherals::take().unwrap();
    let cp = cortex_m::Peripherals::take().unwrap();

    let mut rcc = dp.RCC.constrain();
    let mut gpioa = dp.GPIOA.split(&mut rcc);
    let mut gpiob = dp.GPIOB.split(&mut rcc);

    let button = gpioa.pa0.into_pull_up_input(&mut gpioa.crl);
    let mut led = gpiob.pb0.into_push_pull_output(&mut gpiob.crl);
    let mut delay = cp.SYST.delay(&rcc.clocks);
    let tx = gpioa.pa9.into_alternate_push_pull(&mut gpioa.crh);
    let mut serial = dp.USART1.tx(tx, Config::default().baudrate(115_200.bps()), &mut rcc);

    writeln!(serial, "Rust on {} Hz\r", rcc.clocks.sysclk().to_Hz()).unwrap();
    let mut was_pressed = false;
    let mut presses = 0u32;
    loop {
        let pressed = button.is_low();
        if pressed && !was_pressed {
            presses += 1;
            led.toggle();
            writeln!(serial, "press {presses}\r").unwrap();
        }
        was_pressed = pressed;
        delay.delay_ms(10u32); // also hides contact bounce
    }
}
