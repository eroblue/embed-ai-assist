.syntax unified
.cpu cortex-m3
.thumb
.section .isr_vector,"a",%progbits
.word _estack, boot_start
.rept 74
.word default_handler
.endr
.text
.thumb_func
default_handler:
    b default_handler

.global enter_app
.thumb_func
enter_app:
    dsb
    isb
    msr msp, r0
    bx r1
