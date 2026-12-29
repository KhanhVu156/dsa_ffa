// Bare metal: no library, not even a startup file. Every address comes from the reference manual (RM0008).
#include <stdint.h>

#define REG(address) (*(volatile uint32_t *)(address))
#define RCC_APB2ENR  REG(0x40021018)
#define RCC_APB1ENR  REG(0x4002101C)
#define GPIOA_CRH    REG(0x40010804)
#define GPIOB_CRL    REG(0x40010C00)
#define GPIOB_ODR    REG(0x40010C0C)
#define USART1_SR    REG(0x40013800)
#define USART1_DR    REG(0x40013804)
#define USART1_BRR   REG(0x40013808)
#define USART1_CR1   REG(0x4001380C)
#define TIM2_CR1     REG(0x40000000)
#define TIM2_DIER    REG(0x4000000C)
#define TIM2_SR      REG(0x40000010)
#define TIM2_PSC     REG(0x40000028)
#define TIM2_ARR     REG(0x4000002C)
#define NVIC_ISER0   REG(0xE000E100)

static volatile uint32_t ticks;            // .bss: the startup code below clears it
static uint32_t period_ms = 250;           // .data: the startup code copies it from flash to RAM

static void put(const char *s) {
    while (*s) {
        while (!(USART1_SR & 1 << 7)) {}   // wait for TXE
        USART1_DR = *s++;
    }
}

void tim2_handler(void) {
    TIM2_SR = ~1u;                         // clear UIF first, or the interrupt fires again
    GPIOB_ODR ^= 1 << 0;
    ticks++;
}

int main(void) {
    RCC_APB2ENR |= 1 << 2 | 1 << 3 | 1 << 14;    // clocks for GPIOA, GPIOB, USART1
    RCC_APB1ENR |= 1 << 0;                       // clock for TIM2
    GPIOB_CRL = (GPIOB_CRL & ~0xFu) | 0x2;       // PB0: output, 2 MHz, push-pull
    GPIOA_CRH = (GPIOA_CRH & ~0xF0u) | 0xB0;     // PA9: alternate function, 50 MHz
    USART1_BRR = 8000000 / 115200;
    USART1_CR1 = 1 << 13 | 1 << 3;               // UE, TE

    TIM2_PSC = 8000 - 1;                         // 8 MHz / 8000 = 1 kHz
    TIM2_ARR = period_ms - 1;
    TIM2_DIER = 1;                               // interrupt on update
    TIM2_CR1 = 1;
    NVIC_ISER0 = 1 << 28;                        // TIM2 is IRQ 28

    uint32_t shown = 0;
    for (;;) {
        __asm volatile("wfi");                   // sleep until an interrupt
        if (ticks != shown) {
            shown = ticks;
            put(shown & 1 ? "LED on\r\n" : "LED off\r\n");
        }
    }
}

// ---------- What happens before main ----------
extern uint32_t _sidata, _sdata, _edata, _sbss, _ebss, _estack;

void reset_handler(void) {
    for (uint32_t *from = &_sidata, *to = &_sdata; to < &_edata;) *to++ = *from++;
    for (uint32_t *to = &_sbss; to < &_ebss;) *to++ = 0;
    main();
    for (;;) {}
}

static void trap(void) { for (;;) {} }

__attribute__((section(".isr_vector"), used))
static void (*const vectors[16 + 29])(void) = {
    [0] = (void (*)(void))&_estack,              // word 0: initial stack pointer
    [1] = reset_handler,                         // word 1: where the CPU starts
    [2 ... 15] = trap,
    [16 + 28] = tim2_handler,
};
