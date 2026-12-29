//! An interrupt handler sharing a peripheral with main through critical_section::Mutex.
#![no_std]
#![no_main]

use core::cell::RefCell;
use core::fmt::Write;
use core::sync::atomic::{AtomicU32, Ordering};
use cortex_m_rt::entry;
use critical_section::Mutex;
use panic_halt as _;
use stm32f1xx_hal::{gpio::*, pac, pac::interrupt, prelude::*, serial::Config};

static BUTTON: Mutex<RefCell<Option<PA0<Input<PullUp>>>>> = Mutex::new(RefCell::new(None));
static PRESSES: AtomicU32 = AtomicU32::new(0);

#[interrupt]
fn EXTI0() {
    critical_section::with(|cs| {
        if let Some(button) = BUTTON.borrow_ref_mut(cs).as_mut() {
            button.clear_interrupt_pending_bit(); // or the interrupt fires again at once
        }
    });
    PRESSES.fetch_add(1, Ordering::Relaxed);
}

#[entry]
fn main() -> ! {
    let dp = pac::Peripherals::take().unwrap();
    let mut rcc = dp.RCC.constrain();
    let mut afio = dp.AFIO.constrain(&mut rcc);
    let mut exti = dp.EXTI;
    let mut gpioa = dp.GPIOA.split(&mut rcc);
    let mut gpiob = dp.GPIOB.split(&mut rcc);

    let mut led = gpiob.pb0.into_push_pull_output(&mut gpiob.crl);
    let tx = gpioa.pa9.into_alternate_push_pull(&mut gpioa.crh);
    let mut serial = dp.USART1.tx(tx, Config::default().baudrate(115_200.bps()), &mut rcc);

    let mut button = gpioa.pa0.into_pull_up_input(&mut gpioa.crl);
    button.make_interrupt_source(&mut afio);
    button.trigger_on_edge(&mut exti, Edge::Falling);
    button.enable_interrupt(&mut exti);
    critical_section::with(|cs| BUTTON.replace(cs, Some(button))); // hand it over, then enable
    // SAFETY: the handler only uses BUTTON and PRESSES, and both are ready.
    unsafe { cortex_m::peripheral::NVIC::unmask(pac::Interrupt::EXTI0) };

    let mut shown = 0;
    loop {
        cortex_m::asm::wfi();
        let now = PRESSES.load(Ordering::Relaxed);
        if now != shown {
            shown = now;
            led.toggle();
            writeln!(serial, "falling edges: {now}\r").unwrap();
        }
    }
}
