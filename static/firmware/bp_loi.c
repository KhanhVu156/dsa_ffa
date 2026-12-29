// What a crash looks like: a HardFault handler that reports the cause, then a watchdog that resets the chip.
#include "stm32f1xx.h"
#include <stdio.h>

int _write(int file, char *text, int length) {
    for (int i = 0; i < length; i++) {
        while (!(USART1->SR & USART_SR_TXE)) {}
        USART1->DR = text[i];
    }
    return length;
}

// The CPU has already pushed r0-r3, r12, lr, pc, xpsr. frame points at them.
__attribute__((used)) static void report(const uint32_t *frame) {
    printf("HardFault at pc=%08lx lr=%08lx\r\n", (unsigned long)frame[6], (unsigned long)frame[5]);
    printf("CFSR=%08lx BFAR=%08lx\r\n", (unsigned long)SCB->CFSR, (unsigned long)SCB->BFAR);
    for (;;) {}                                    // stop feeding the watchdog: it resets the chip
}

__attribute__((naked)) void HardFault_Handler(void) {
    __asm volatile("tst lr, #4\n ite eq\n mrseq r0, msp\n mrsne r0, psp\n b report");
}

static void feed(void) { IWDG->KR = 0xAAAA; }

int main(void) {
    RCC->APB2ENR |= RCC_APB2ENR_IOPAEN | RCC_APB2ENR_USART1EN;
    GPIOA->CRH = (GPIOA->CRH & ~0xF0u) | 0xB0;
    USART1->BRR = 8000000 / 115200;
    USART1->CR1 = USART_CR1_UE | USART_CR1_TE;

    if (RCC->CSR & RCC_CSR_IWDGRSTF) {
        RCC->CSR |= RCC_CSR_RMVF;
        printf("restarted by the watchdog\r\n");
        for (;;) __WFI();
    }
    printf("cold start\r\n");

    IWDG->KR = 0x5555;                             // unlock PR and RLR
    IWDG->PR = 4;                                  // 40 kHz / 64 = 625 Hz
    IWDG->RLR = 312;                               // about 0.5 s
    IWDG->KR = 0xCCCC;                             // start: from now on it cannot be stopped

    for (int i = 0; i < 3; i++) {
        for (volatile int d = 0; d < 80000; d++) {}
        feed();
        printf("still alive\r\n");
    }
    *(volatile uint32_t *)0x30000000 = 1;          // nothing lives at this address
    for (;;) {}
}
