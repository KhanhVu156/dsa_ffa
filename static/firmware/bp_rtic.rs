//! RTIC 2: tasks run from interrupts, and the framework proves that shared data is safe.
#![no_std]
#![no_main]

use panic_halt as _;

#[rtic::app(device = stm32f1xx_hal::pac, dispatchers = [SPI1])]
mod app {
    use core::fmt::Write;
    use stm32f1xx_hal::{gpio::*, pac, prelude::*, serial::{Config, Tx}, timer::{CounterHz, Event}};

    #[shared]
    struct Shared {
        presses: u32,
    }

    #[local]
    struct Local {
        button: PA0<Input<PullUp>>,
        led: PB0<Output<PushPull>>,
        timer: CounterHz<pac::TIM2>,
        serial: Tx<pac::USART1>,
    }

    #[init]
    fn init(cx: init::Context) -> (Shared, Local) {
        let dp = cx.device;
        let mut rcc = dp.RCC.constrain();
        let mut afio = dp.AFIO.constrain(&mut rcc);
        let mut exti = dp.EXTI;
        let mut gpioa = dp.GPIOA.split(&mut rcc);
        let mut gpiob = dp.GPIOB.split(&mut rcc);

        let mut button = gpioa.pa0.into_pull_up_input(&mut gpioa.crl);
        button.make_interrupt_source(&mut afio);
        button.trigger_on_edge(&mut exti, Edge::Falling);
        button.enable_interrupt(&mut exti);
        let led = gpiob.pb0.into_push_pull_output(&mut gpiob.crl);
        let tx = gpioa.pa9.into_alternate_push_pull(&mut gpioa.crh);
        let serial = dp.USART1.tx(tx, Config::default().baudrate(115_200.bps()), &mut rcc);
        let mut timer = dp.TIM2.counter_hz(&mut rcc);
        timer.start(2.Hz()).unwrap();
        timer.listen(Event::Update);

        (Shared { presses: 0 }, Local { button, led, timer, serial })
    }

    // Priority 2: may interrupt blink and report
    #[task(binds = EXTI0, priority = 2, shared = [presses], local = [button])]
    fn pressed(mut cx: pressed::Context) {
        cx.local.button.clear_interrupt_pending_bit();
        let n = cx.shared.presses.lock(|p| {
            *p += 1;
            *p
        });
        report::spawn(n).ok(); // printing is slow, so leave it to a low-priority task
    }

    #[task(binds = TIM2, priority = 1, local = [led, timer])]
    fn blink(cx: blink::Context) {
        cx.local.timer.clear_interrupt(Event::Update);
        cx.local.led.toggle();
    }

    #[task(priority = 1, local = [serial])]
    async fn report(cx: report::Context, n: u32) {
        writeln!(cx.local.serial, "press {n}\r").ok();
    }
}
