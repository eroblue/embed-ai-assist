#include "app_boot.h"
#include "uart_init.h"
#include <stdint.h>
#define REG32(addr) (*(volatile uint32_t *)(addr))
#define SCB_VTOR    REG32(0xE000ED08u)
#define APP1_BASE   0x08004000u
#define APP1_END    0x0803D800u

extern void enter_app(uint32_t stack, uint32_t reset) __attribute__((noreturn));

void app_boot(void)
{
    uint32_t stack = REG32(APP1_BASE);
    uint32_t reset = REG32(APP1_BASE + 4);
    if (stack <= 0x20000000u || stack > 0x20010000u || (stack & 7u) ||
        !(reset & 1u) || reset < APP1_BASE + 8 || reset >= APP1_END) {
        boot_uart_write("BOOT: invalid APP1 vector\r\n");
        for (;;) {}
    }
    boot_uart_stop();
    SCB_VTOR = APP1_BASE;
    enter_app(stack, reset);
}
