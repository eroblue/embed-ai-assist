---
name: app_boot_flow
status: approved
approved_by: user
approved_at: 2026-12-04
version: 1.0
---

```mermaid
flowchart TD
    A[复位，从 Boot 向量启动] --> B[使用 HSI 和 USART1 PA9 输出 BOOT: start]
    B --> C{APP1 初始栈位于 SRAM 且对齐，复位向量为 APP1 区内 Thumb 地址？}
    C -->|否| D[打印 invalid APP1 vector 并停机]
    C -->|是| E[等待发送完成，关闭串口，将 VTOR 指向 APP1]
    E --> F[加载 APP1 的 MSP 并跳入复位入口]
```
