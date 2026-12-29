// Benchmark: count CPU cycles with the DWT counter. The Cortex-M3 has integer division but no floating-point unit.
#include "stm32f1xx.h"
#include <math.h>
#include <stdio.h>

static volatile uint32_t u = 1234567, v = 89, out;
static volatile float x = 1.5f, y = 2.25f, fout;
static uint8_t data[1024];

int _write(int file, char *text, int length) {
    for (int i = 0; i < length; i++) {
        while (!(USART1->SR & USART_SR_TXE)) {}
        USART1->DR = text[i];
    }
    return length;
}

static uint32_t crc_bits(const uint8_t *p, int n) {
    uint32_t c = 0xFFFFFFFF;
    while (n--) {
        c ^= *p++;
        for (int i = 0; i < 8; i++) c = c >> 1 ^ (0xEDB88320 & -(c & 1));
    }
    return ~c;
}

static uint32_t table[256];
static uint32_t crc_table(const uint8_t *p, int n) {
    uint32_t c = 0xFFFFFFFF;
    while (n--) c = c >> 8 ^ table[(c ^ *p++) & 0xFF];
    return ~c;
}

#define MEASURE(name, code) do {                                    \
        uint32_t start = DWT->CYCCNT;                               \
        code;                                                       \
        uint32_t cycles = DWT->CYCCNT - start - overhead;           \
        printf("%-20s %8lu cycles\r\n", name, (unsigned long)cycles); \
    } while (0)

int main(void) {
    RCC->APB2ENR |= RCC_APB2ENR_IOPAEN | RCC_APB2ENR_USART1EN;
    GPIOA->CRH = (GPIOA->CRH & ~0xF0u) | 0xB0;
    USART1->BRR = 8000000 / 115200;
    USART1->CR1 = USART_CR1_UE | USART_CR1_TE;
    CoreDebug->DEMCR |= CoreDebug_DEMCR_TRCENA_Msk;                 // switch the trace unit on
    DWT->CYCCNT = 0;
    DWT->CTRL |= DWT_CTRL_CYCCNTENA_Msk;

    for (int i = 0; i < 256; i++) { uint32_t c = i; for (int k = 0; k < 8; k++) c = c >> 1 ^ (0xEDB88320 & -(c & 1)); table[i] = c; }
    for (int i = 0; i < 1024; i++) data[i] = i * 7;

    uint32_t t = DWT->CYCCNT, overhead = DWT->CYCCNT - t;
    MEASURE("integer add", out = u + v);
    MEASURE("integer multiply", out = u * v);
    MEASURE("integer divide", out = u / v);
    MEASURE("float multiply", fout = x * y);
    MEASURE("float divide", fout = x / y);
    MEASURE("sinf", fout = sinf(x));
    MEASURE("CRC-32, 1 KB, bits", out = crc_bits(data, 1024));
    uint32_t a = out;
    MEASURE("CRC-32, 1 KB, table", out = crc_table(data, 1024));
    printf("both CRCs equal: %s\r\n", a == out ? "yes" : "no");
    for (;;) __WFI();
}
