/* Polling boot: disable SysTick and clear device IRQ enables and pending bits. */
#include "nvic_init.h"
#include <stdint.h>
void nvic_init(void)
{
    *(volatile uint32_t *)0xE000E010u = 0;
    for (unsigned bank = 0; bank < 2; ++bank) {
        ((volatile uint32_t *)0xE000E180u)[bank] = UINT32_MAX;
        ((volatile uint32_t *)0xE000E280u)[bank] = UINT32_MAX;
    }
}
