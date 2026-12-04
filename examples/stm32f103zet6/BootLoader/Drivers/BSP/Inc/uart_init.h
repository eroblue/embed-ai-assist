#ifndef UART_INIT_H
#define UART_INIT_H
void uart_init(void);
void boot_uart_write(const char *s);
void boot_uart_stop(void);
#endif
