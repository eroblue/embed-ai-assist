/* STM32F103ZE APP1 slot; Boot owns the first 16 KiB. */
ENTRY(Reset_Handler)

_Min_Heap_Size  = 0x200;   /* 512B 堆（malloc 用；纯裸机可改 0） */
_Min_Stack_Size = 0x400;   /* 1KB 栈 */

MEMORY
{
  FLASH (rx)  : ORIGIN = 0x08004000, LENGTH = 230K
  RAM   (rwx) : ORIGIN = 0x20000000, LENGTH = 64K
}

_estack = ORIGIN(RAM) + LENGTH(RAM);    /* 栈顶 = RAM 末尾（Cortex-M 满递减栈） */

SECTIONS
{
  .isr_vector :
  {
    . = ALIGN(4);
    KEEP(*(.isr_vector))
    . = ALIGN(4);
  } > FLASH

  .text :
  {
    . = ALIGN(4);
    *(.text*)
    *(.rodata*)
    KEEP(*(.init))
    KEEP(*(.fini))
    . = ALIGN(4);
    _etext = .;
  } > FLASH

  .ARM.extab   : { *(.ARM.extab* .gnu.linkonce.armextab.*) } > FLASH
  .ARM.exidx   : { __exidx_start = .; *(.ARM.exidx*) __exidx_end = .; } > FLASH

  /* .data 初值在 FLASH，启动时由 Reset_Handler 拷贝到 RAM */
  _sidata = LOADADDR(.data);
  .data :
  {
    . = ALIGN(4);
    _sdata = .;
    *(.data*)
    . = ALIGN(4);
    _edata = .;
  } > RAM AT > FLASH

  .bss (NOLOAD) :
  {
    . = ALIGN(4);
    _sbss = .;
    *(.bss*)
    *(COMMON)
    . = ALIGN(4);
    _ebss = .;
  } > RAM

  ._user_heap_stack (NOLOAD) :
  {
    . = ALIGN(8);
    PROVIDE(end = .);
    . = . + _Min_Heap_Size + _Min_Stack_Size;
    . = ALIGN(8);
  } > RAM

  /DISCARD/ : { *(.comment) }
}