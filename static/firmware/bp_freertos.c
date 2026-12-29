// FreeRTOS on a real Cortex-M3: two tasks, a queue, a mutex and a software timer.
// Built with the unmodified FreeRTOS kernel; the scheduler uses SVC, PendSV and SysTick.
#include "stm32f1xx.h"
#include "FreeRTOS.h"
#include "queue.h"
#include "semphr.h"
#include "task.h"
#include "timers.h"
#include <stdarg.h>
#include <stdio.h>

typedef struct { uint32_t number, sent_at; } Message;

static QueueHandle_t queue;
static SemaphoreHandle_t uart_lock;

static void print(const char *format, ...) {
    char text[80];
    va_list args;
    va_start(args, format);
    vsnprintf(text, sizeof text, format, args);
    va_end(args);
    xSemaphoreTake(uart_lock, portMAX_DELAY);      // one task owns the UART at a time
    for (const char *c = text; *c; c++) {
        while (!(USART1->SR & USART_SR_TXE)) taskYIELD();
        USART1->DR = *c;
    }
    xSemaphoreGive(uart_lock);
}

static void producer(void *arg) {
    TickType_t next = xTaskGetTickCount();
    for (uint32_t n = 1;; n++) {
        Message m = { n, xTaskGetTickCount() };
        xQueueSend(queue, &m, 0);
        vTaskDelayUntil(&next, pdMS_TO_TICKS(250));   // a fixed period, not a fixed pause
    }
}

static void consumer(void *arg) {
    Message m;
    for (;;) {
        xQueueReceive(queue, &m, portMAX_DELAY);     // sleeps until a message arrives
        print("message %lu sent at %lu ms\r\n", (unsigned long)m.number, (unsigned long)m.sent_at);
    }
}

static void blink(TimerHandle_t timer) { GPIOB->ODR ^= 1 << 0; }

int main(void) {
    RCC->APB2ENR |= RCC_APB2ENR_IOPAEN | RCC_APB2ENR_IOPBEN | RCC_APB2ENR_USART1EN;
    GPIOB->CRL = (GPIOB->CRL & ~0xFu) | 0x2;          // PB0: push-pull output
    GPIOA->CRH = (GPIOA->CRH & ~0xF0u) | 0xB0;        // PA9: alternate function, USART1 TX
    USART1->BRR = 8000000 / 115200;
    USART1->CR1 = USART_CR1_UE | USART_CR1_TE;

    queue = xQueueCreate(4, sizeof(Message));
    uart_lock = xSemaphoreCreateMutex();
    xTaskCreate(producer, "producer", 128, NULL, 2, NULL);
    xTaskCreate(consumer, "consumer", 256, NULL, 1, NULL);
    xTimerStart(xTimerCreate("blink", pdMS_TO_TICKS(100), pdTRUE, NULL, blink), 0);
    vTaskStartScheduler();
    for (;;) {}                                       // reached only when the heap is too small
}

void vApplicationStackOverflowHook(TaskHandle_t task, char *name) { __BKPT(3); }
