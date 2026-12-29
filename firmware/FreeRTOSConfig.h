// Settings for an STM32F103C8 running from its 8 MHz internal oscillator
#pragma once
#define configCPU_CLOCK_HZ                    8000000
#define configTICK_RATE_HZ                    1000
#define configUSE_PREEMPTION                  1
#define configUSE_TIME_SLICING                1
#define configMAX_PRIORITIES                  5
#define configMINIMAL_STACK_SIZE              128
#define configMAX_TASK_NAME_LEN               12
#define configTICK_TYPE_WIDTH_IN_BITS         TICK_TYPE_WIDTH_32_BITS
#define configTOTAL_HEAP_SIZE                 8192
#define configUSE_MUTEXES                     1
#define configUSE_TIMERS                      1
#define configTIMER_TASK_PRIORITY             3
#define configTIMER_QUEUE_LENGTH              5
#define configTIMER_TASK_STACK_DEPTH          128
#define configUSE_IDLE_HOOK                   0
#define configUSE_TICK_HOOK                   0
#define configCHECK_FOR_STACK_OVERFLOW        2
#define configPRIO_BITS                       4
#define configKERNEL_INTERRUPT_PRIORITY       (15 << 4)
#define configMAX_SYSCALL_INTERRUPT_PRIORITY  (5 << 4)
#define configASSERT(x)                       do { if (!(x)) __asm volatile("bkpt 2"); } while (0)
#define INCLUDE_vTaskDelayUntil               1
#define INCLUDE_vTaskDelay                    1
#define INCLUDE_vTaskSuspend                  1
#define vPortSVCHandler     SVC_Handler
#define xPortPendSVHandler  PendSV_Handler
#define xPortSysTickHandler SysTick_Handler
