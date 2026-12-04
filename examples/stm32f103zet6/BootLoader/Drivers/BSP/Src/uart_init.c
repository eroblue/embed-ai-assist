#include "uart_init.h"
#include <stdint.h>
#define REG32(addr) (*(volatile uint32_t *)(addr))
#define GPIOA_CRH   REG32(0x40010804u)
#define USART1_SR   REG32(0x40013800u)
#define USART1_DR   REG32(0x40013804u)
#define USART1_BRR  REG32(0x40013808u)
#define USART1_CR1  REG32(0x4001380Cu)

void boot_uart_write(const char *s)
{
    while (*s) {
        while (!(USART1_SR & (1u << 7))) {}
        USART1_DR = (uint8_t)*s++;
    }
    while (!(USART1_SR & (1u << 6))) {}
}

void uart_init(void)
{
    GPIOA_CRH = (GPIOA_CRH & ~(15u << 4)) | (11u << 4); /* PA9 alternate push-pull */
    USART1_BRR = 69u; /* round(8 MHz / 115200) */
    USART1_CR1 = (1u << 13) | (1u << 3);
}

void boot_uart_stop(void)
{
    USART1_CR1 = 0;
}
