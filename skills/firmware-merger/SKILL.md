---
name: firmware-merger
description: "S6 固件合并。用户要求合并 STM32F103ZET6 的 Boot 和 APP1 BIN 或 S12 选中 S6 时调用，生成合并镜像和可供 S9 使用的状态。"
---

# S6 firmware-merger 固件合并

## 用途

合并 STM32F103ZET6 的 Boot 与 APP1。可独立执行，也可在 S12 中选用。若同轮包含构建或烧录，执行顺序为 S7b → S6 → S9。

## 目录结构

`scripts/merge.py` 是入口，`schemas/` 校验配置、构建记录、清单和状态。详细边界见 [Flash 布局](references/flash_layout.md)，产物格式见 [清单示例](assets/merge_manifest.example.json)。

## 输入

传入 App 项目配置。默认分别读取 BootLoader 和 App 的 S7b 成功记录，以各自目标目录解析 BIN 路径。显式输入时同时提供 `--boot` 和 `--app`，路径相对于项目配置所在目录。

## 输出

每次执行写入 App 目标下的 `outputs/s6/<run_id>/merge.bin` 和 `merge_manifest.json`。配置可指定输出目录。成功时 `App/state.json` 的 `firmware.merged_path` 和 `firmware.merged_base_address` 指向本轮镜像和烧录基址。

## 执行步骤

1. 运行下方入口。脚本加锁并登记 running，核对目标、分区和输入。
2. 脚本复用独立工具合并，再回读校验两段数据和填充，发布清单并登记 done。
3. 向用户报告输出路径、大小和 SHA256。退出码 1 表示合并失败，2 表示配置或参数错误。失败时停止当前方案。后续选中 S9 时使用其默认入口消费 S6 产物。

## 使用方法

```bash
python skills/firmware-merger/scripts/merge.py --config examples/stm32f103zet6/config.json
```

## 依赖

Python 3.10+、jsonschema 和仓库内 tools/firmware_merge.py。CLI 可离线运行。

## 禁止事项

只写 App 的 firmware 状态和 S6 产物。保护项目配置、输入 BIN、APP2 与参数区。编译、发布和烧录由各自 Skill 执行。
