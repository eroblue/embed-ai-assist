/* Reset entry uses HSI with APB2 at 8 MHz. Enable the GPIOA and USART1 clocks. */
#include "clock_init.h"
#include <stdint.h>
#define RCC_APB2ENR (*(volatile uint32_t *)0x40021018u)
void clock_init(void)
{
    RCC_APB2ENR |= (1u << 2) | (1u << 14);
    (void)RCC_APB2ENR;
}
