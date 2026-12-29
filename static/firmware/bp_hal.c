// ST's HAL library: 72 MHz clock from the crystal, a button interrupt, PWM from TIM3 and printf over USART1.
#include "stm32f1xx_hal.h"
#include <stdio.h>

static UART_HandleTypeDef uart;
static TIM_HandleTypeDef pwm;
static volatile uint32_t presses;

void SysTick_Handler(void) { HAL_IncTick(); }
void EXTI0_IRQHandler(void) { HAL_GPIO_EXTI_IRQHandler(GPIO_PIN_0); }

void HAL_GPIO_EXTI_Callback(uint16_t pin) {
    static uint32_t last;
    if (HAL_GetTick() - last > 50) presses++;      // ignore contact bounce
    last = HAL_GetTick();
}

int _write(int file, char *text, int length) {     // printf ends up here
    HAL_UART_Transmit(&uart, (uint8_t *)text, length, HAL_MAX_DELAY);
    return length;
}

static void clock_72mhz(void) {
    RCC_OscInitTypeDef osc = {
        .OscillatorType = RCC_OSCILLATORTYPE_HSE, .HSEState = RCC_HSE_ON,
        .PLL = { .PLLState = RCC_PLL_ON, .PLLSource = RCC_PLLSOURCE_HSE, .PLLMUL = RCC_PLL_MUL9 },
    };
    RCC_ClkInitTypeDef clk = {
        .ClockType = RCC_CLOCKTYPE_SYSCLK | RCC_CLOCKTYPE_HCLK | RCC_CLOCKTYPE_PCLK1 | RCC_CLOCKTYPE_PCLK2,
        .SYSCLKSource = RCC_SYSCLKSOURCE_PLLCLK, .AHBCLKDivider = RCC_SYSCLK_DIV1,
        .APB1CLKDivider = RCC_HCLK_DIV2, .APB2CLKDivider = RCC_HCLK_DIV1,
    };
    HAL_RCC_OscConfig(&osc);
    HAL_RCC_ClockConfig(&clk, FLASH_LATENCY_2);    // 72 MHz needs two flash wait states
}

static void pins(void) {
    __HAL_RCC_GPIOA_CLK_ENABLE();
    __HAL_RCC_GPIOB_CLK_ENABLE();
    __HAL_RCC_AFIO_CLK_ENABLE();
    HAL_GPIO_Init(GPIOA, &(GPIO_InitTypeDef){ .Pin = GPIO_PIN_9, .Mode = GPIO_MODE_AF_PP, .Speed = GPIO_SPEED_FREQ_HIGH });
    HAL_GPIO_Init(GPIOB, &(GPIO_InitTypeDef){ .Pin = GPIO_PIN_0, .Mode = GPIO_MODE_AF_PP, .Speed = GPIO_SPEED_FREQ_LOW });
    HAL_GPIO_Init(GPIOA, &(GPIO_InitTypeDef){ .Pin = GPIO_PIN_0, .Mode = GPIO_MODE_IT_FALLING, .Pull = GPIO_PULLUP });
    HAL_NVIC_EnableIRQ(EXTI0_IRQn);
}

int main(void) {
    HAL_Init();
    clock_72mhz();
    pins();

    __HAL_RCC_USART1_CLK_ENABLE();
    uart.Instance = USART1;
    uart.Init = (UART_InitTypeDef){ .BaudRate = 115200, .Mode = UART_MODE_TX };
    HAL_UART_Init(&uart);

    __HAL_RCC_TIM3_CLK_ENABLE();
    pwm.Instance = TIM3;
    pwm.Init = (TIM_Base_InitTypeDef){ .Prescaler = 72 - 1, .Period = 1000 - 1 };   // 1 kHz
    HAL_TIM_PWM_Init(&pwm);
    HAL_TIM_PWM_ConfigChannel(&pwm, &(TIM_OC_InitTypeDef){ .OCMode = TIM_OCMODE_PWM1, .Pulse = 100 }, TIM_CHANNEL_3);
    HAL_TIM_PWM_Start(&pwm, TIM_CHANNEL_3);

    printf("SYSCLK %lu Hz\r\n", (unsigned long)HAL_RCC_GetSysClockFreq());
    for (uint32_t shown = 0;;) {
        if (presses != shown) {
            shown = presses;
            uint32_t duty = shown % 5 * 25;
            __HAL_TIM_SET_COMPARE(&pwm, TIM_CHANNEL_3, duty * 10);
            printf("press %lu: duty %lu %%\r\n", (unsigned long)shown, (unsigned long)duty);
        }
        HAL_Delay(10);
    }
}
