#include "board_init.h"
#include "clock_init.h"
#include "nvic_init.h"
#include "uart_init.h"
void board_init(void)
{
    clock_init();
    nvic_init();
    uart_init();
}
