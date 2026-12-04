#include "app.h"
#include "app_boot.h"
#include "uart_init.h"

void app_start(void)
{
    boot_uart_write("BOOT: start\r\n");
    app_boot();
}
