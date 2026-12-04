#include "board_init.h"
#include "app.h"

void boot_start(void)
{
    board_init();
    app_start();
    for (;;) {}
}
