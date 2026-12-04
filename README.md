# embed-ai-assist

嵌入式软件开发 AI 辅助开发框架：从原理图、MCU 数据手册、功能规格书，到代码生成、编译、
固件合并、烧录、串口测试的全流程 Skill 编排。

## 目录结构

- `skills/`：所有 AI Skill 的定义（每个 Skill 是一个独立目录）
- `platforms/`：芯片平台资料库（数据手册、标准库、CMSIS 等，只读共享）
- `examples/`：验证和演示工程（每个示例自包含）
- `projects/`：实际项目工作区（每个项目自包含）
- `config.json`：全局配置（工具路径等）

每个示例和项目都有独立的 `config.json` 与 App / BootLoader 双工程结构
（`state.json` / 源码目录 / `outputs` / IDE 工程目录位于 `<项目根>/<build_target>/`，
`build_target` 缺省 `App`；`docs/` / `references/` 等共享资源在项目根），
通过分层配置机制与根目录的全局配置协同工作。详见「配置加载规则」。

### 详细目录树

```
embed-ai-assist/
├── skills/                              # 所有 Skill
│   ├── schematic-reader/                # S1 原理图解析（参考实现）
│   ├── spec-reader/                     # S2 规格书阅读器（md/docx/pdf → spec.json 结构化需求）
│   ├── datasheet-extractor/             # S3 芯片手册提取（SVD > SDK 头文件 > PDF；8 位平台走单手册 PDF 适配器）
│   ├── circuit-investigator/            # S4 电路侦查（S1×S3 交叉验证 → 硬件事实）
│   ├── hardware-initializer/            # S5a 硬件初始化（时钟/GPIO/NVIC/外设 → Drivers/BSP/）
│   ├── port-contract-and-app/           # S5b Port 契约 + APP（已实现，rule/Agent 三段式 + 流程图驱动增量）
│   ├── port-implementer/                # S5c Port 实现（已实现，rule/Agent 三段式 + 能力缺口前置 + per-peripheral 增量生成 + code-fix 分支）
│   ├── firmware-merger/                 # S6 合并 Boot 与 APP1，生成镜像与校验清单
│   ├── toolchain-setup/                 # S7a 工具链检测与安装（已实现一期：检测跳过 + 手动指引；可选旁路技能）
│   ├── build/                           # S7b 编译构建（已实现：Keil/GCC-Make CLI 全链路 + Makefile/链接脚本自动生成 + 日志解析 + bin/hex 转换 + GUI 机制框架）
│   ├── unit-test/                       # S8 主机侧 C 单元测试（范围选择 + Agent 用例/Mock + 编译运行/结果校验）
│   ├── flash/                           # S9 烧录（已实现一期：J-Link Commander CLI 全链路；jflash/stlink/openocd/pyocd/GUI 按演进路径）
│   ├── serial-monitor/                  # S10 串口采集（Windows Tkinter GUI + CLI；RX-only，原始/可读日志与会话清单）
│   ├── log-analyzer/                    # S11 日志现象提取（错误/关键流程/重复记录 + 证据引用）
│   └── workflow-runner/                 # S12 配置和监控命名工作流
├── platforms/                           # 共享的芯片资料库（只读）
│   ├── stm32f103zet6/
│   │   ├── datasheets/                  # PDF 手册（人类阅读）
│   │   │   ├── STM32F103ZET6.pdf        #   数据手册
│   │   │   └── STM32F10x_Reference_Manual.pdf  # 参考手册
│   │   ├── svd/                         # CMSIS-SVD（机器可读，S3 优先数据源）
│   │   │   └── STM32F103xx.svd
│   │   ├── sdk/                         # 厂商 SDK（机器可读）
│   │   │   ├── cmsis/                  #   core_cm3.h / stm32f10x.h / system_stm32f10x.*
│   │   │   ├── startup/                #   启动文件（arm / gcc_ride7）
│   │   │   └── std_periph_lib/         #   标准外设库（inc/ + src/）
│   │   ├── schematics/                  # 参考原理图（WarShip SCH.pdf）
│   │   ├── linker_scripts/              # 链接脚本（待填充）
│   │   └── templates/                   # 工程模板（待填充）
│   ├── gd32f205vet6/
│   │   ├── datasheets/                  # GD32F205xx 数据手册 + GD32F20x 用户手册
│   │   ├── svd/                         # GD32F20x.svd
│   │   ├── sdk/                         # 厂商 SDK（机器可读）
│   │   │   ├── cmsis/                  #   gd32f20x.h / system_gd32f20x.h / core_*.h
│   │   │   └── std_periph_lib/         #   标准外设库（inc/ + src/）
│   │   ├── schematics/                  # 参考原理图（待填充）
│   │   ├── linker_scripts/              # 链接脚本（待填充）
│   │   └── templates/                   # 工程模板（待填充）
│   └── ft61f14x/                        # 8 位 MCU 平台（FT61F14X）
│       └── datasheets/                  # 中文数据手册（单手册模式：无 SVD/SDK，S3 以 PDF 为唯一数据源）
├── examples/                            # 验证/演示工程
│   ├── stm32f103zet6/
│   │   ├── config.json                  # 本示例的配置（项目层，含 build_target）
│   │   ├── docs/                        # 输入文档（功能/软件规格书，S2/S5b 读取）
│   │   ├── references/                  # 参考材料（demos/ sdk/ existing_project/）
│   │   ├── schematic/                   # 本示例的原理图
│   │   ├── workflows/                   # S12 命名方案（编译、合并与上板验证）
│   │   ├── App/                         # 目标工程（build_target 缺省 App）
│   │   │   ├── state.json               # 运行时状态（每目标独立）
│   │   │   ├── MDK-ARM/                 # IDE 工程目录（IAR 为 IAR/，8 位为 Project/；编译输出在 Objects/）
│   │   │   ├── Core/                    # MCU 平台相关（Inc/ 设备头 + Src/ it/system 源 + Startup/ 启动文件，用户手动放）
│   │   │   ├── Drivers/                 # BSP（S5a+S5b）/ Port（S5b 接口+S5c 实现）/ CMSIS（仅 Cortex 内核文件）/ HAL
│   │   │   ├── App/                     # 应用逻辑（S5b 输出）
│   │   │   └── outputs/                 # 本目标输出（网表/Excel/硬件事实/s5a/s5b 等）
│   │   └── BootLoader/                  # 目标工程（结构同 App）
│   ├── gd32f205vet6/                    # 结构同上（App + BootLoader 双工程）
│   └── ft61f14x/                        # 8 位 MCU 示例（arch_family=mcu8 / flat：无 Core/CMSIS/HAL_Driver，
│                                        #   IDE 目录为 Project/，S5a SFR 直访生成 board_init 等 5 模块）
├── projects/                           # 实际项目工作区
│   └── my_project/                     # 结构同 examples（App/ + BootLoader/ 双工程）
├── tools/                               # Windows 工具（固件合并、串口采集、工作流配置）
├── schemas/                             # 全局契约（config/state schema）
├── workflows/                           # 工作流定义
├── docs/                                # 文档（skill 模板、skill_requirements/）
├── config.json                          # 全局配置（工具路径等）
└── README.md
```

## 配置加载规则（config.json 分层机制）

配置分两层：**根目录全局配置** + **项目/示例配置**，Skill 启动时按以下顺序加载：

```
第 1 步：加载根目录 config.json       → 得到全局默认值
第 2 步：加载项目/示例 config.json    → 覆盖或补充
第 3 步：合并结果                      → 最终生效的配置
```

合并规则：深合并（dict 递归合并），项目配置的值覆盖全局配置的同名项，全局独有的字段保留。

### 根目录 config.json（全局默认）

```json
{
  "tool_paths": {
    "keil": "C:/Keil_v5/UV4/UV4.exe",
    "keil_fromelf": "C:/Keil_v5/ARM/ARMCLANG/bin/fromelf.exe",
    "iar": "C:/Program Files/IAR Systems/Embedded Workbench/common/bin/IarBuild.exe",
    "gcc": "C:/gcc-arm/bin/arm-none-eabi-gcc.exe",
    "make": "C:/gnu-make/bin/make.exe",
    "cmake": "C:/cmake/bin/cmake.exe",
    "jflash": "C:/Program Files/SEGGER/JLink/JFlash.exe",
    "python": "C:/Python314/python.exe"
  },
  "platforms_root": "platforms/",
  "skills_root": "skills/"
}
```

> `tool_paths` 为机器属性（工具装在哪），全局共享；除 `keil`/`python`/`jflash` 外均可省略——
> `keil_fromelf` 从 Keil 根按 `ARM/ARMCLANG|ARMCC/bin/` 自动推导、`iar_ielftool` 从 IarBuild
> 同目录探测、`gcc_objcopy` 从 gcc 同目录探测；缺哪些 S7a toolchain-setup 会检测并给出
> 安装指引（开源工具经确认后安装，商业工具仅手动指引）。
> S9 烧录工具键：`jlink`（J-Link Commander，未配置时从 `jflash` 同目录探测——两者同在
> SEGGER 安装目录）、`stlink_cli` / `openocd` / `pyocd`（三/四期演进项）——烧录工具
> 完全用户自管理，缺失时 S9 报错并给出官方下载指引，不自动安装。

### 项目 config.json（项目特有，如 examples/stm32f103zet6/config.json）

```json
{
  "platform": "stm32f103zet6",
  "project": {
    "build_target": "App",
    "architecture": "layered",
    "rtos": "none",
    "power": { "enabled": false },
    "build_system": "keil",
    "build_config": "Template",
    "flash_offset": 0,
    "flash_tool": "jlink",
    "vendor_ide": null,
    "vendor_ide_output_dir": null
  },
  "schematic_path": "schematic/STM32F103ZET6_MinSystem/STM32F103ZET6_MinSystem.SchDoc",
  "datasheet_path": "platforms/stm32f103zet6/datasheets/STM32F103ZET6.pdf",
  "datasheet_secondary_path": "platforms/stm32f103zet6/datasheets/STM32F10x_Reference_Manual.pdf",
  "svd_path": "platforms/stm32f103zet6/svd/STM32F103xx.svd",
  "sdk_header_path": "platforms/stm32f103zet6/sdk/cmsis/stm32f10x.h",
  "stdperiph_lib_path": "platforms/stm32f103zet6/sdk/std_periph_lib",
  "output_dir": "outputs/"
}
```

> `build_system`/`build_config` 等为工程属性（S7b build 消费），写在项目层：
> `build_system` 缺省 `null` 时 S7b 按工程文件自动推断（`*.uvprojx`→keil、`*.ewp`→iar、
> `Makefile`→gcc_make、`CMakeLists.txt`→gcc_cmake；多候选/零候选报错）；`build_config` 缺省
> 取工程内唯一 target/configuration 名（多 target 且未显式配置时报错，不猜）；
> 厂家自研 IDE 无 CLI 时显式配 `build_system=vendor_ide` + `vendor_ide` 标识走 GUI 编译机制
> （不参与推断，mcu8 平台必须显式配置）。示例工程当前未配置这两项，走自动推断。

### 工程选项（project 段）

以下工程级开关决定目标工程与 S5 代码生成形态：`build_target` 由 S1–S5 全部 Skill
消费（决定 `state.json` / 源码目录 / `outputs` / IDE 工程目录所在的目标工程根）；
`build_system` 等构建字段由 S7b build 消费（工具路径在全局层 `tool_paths`）；
其余由 S5a 读取校验后写入 `state.json`，S5b/S5c 消费（S5c 校验三者一致性）。
枚举值填错时，任一 Skill 加载配置即报错并列出合法值——
契约统一由根目录 `schemas/config.schema.json` 定义，字段名拼错也会被拦截。

| 配置项 | 枚举值 | 缺省 | 作用 |
|-------|--------|------|------|
| `project.build_target` | `App` / `BootLoader` | `App` | 目标工程：S1–S5 的 `state.json` / 源码目录 / `outputs` / IDE 工程目录均位于 `<项目根>/<build_target>/`（`docs/` / `references/` 共享于项目根） |
| `project.arch_family` | `cortex_m` / `mcu8` | `cortex_m` | MCU 家族：`mcu8` 触发 8 位形态——S3 单手册提取（无 SVD/SDK，PDF 为唯一数据源）、S5a SFR 直访生成、目录骨架无 Core/CMSIS/HAL_Driver、IDE 目录为 `Project/` |
| `project.architecture` | `flat` / `layered` / `full` | `layered`（32 位惯例） | 软件分层程度：`flat` 单层平铺（8 位 MCU，`board_init.c`，无 Port 层）；`layered` HAL+APP（`hal_init.c`）；`full` HAL+Port+APP 全分层 |
| `project.rtos` | `none` / `FreeRTOS` / `RT-Thread` / `Zephyr` | `none`（裸机） | RTOS 类型：决定 S5b 的 main.c 骨架（裸机 `while(1)` / RTOS `osal_kernel_start`）与 S5c 的 OSAL 移植层；`flat` + RTOS 仍生成 `osal_port.h`（OSAL 与 Port 正交） |
| `project.power.enabled` | `true` / `false` | `false` | 是否启用低功耗设计：S5a 据此生成低功耗初始化代码（策略见 S5a `references/low_power_strategies.md`） |
| `project.build_system` | `keil` / `iar` / `gcc_make` / `gcc_cmake` / `vendor_ide` / `null` | `null`（自动推断） | 构建系统（S7b build 消费）：缺省按工程文件证据推断（`*.uvprojx`→keil、`*.ewp`→iar、`Makefile`→gcc_make、`CMakeLists.txt`→gcc_cmake；多候选/零候选报错，不猜）；显式 `gcc_make` 且工程根无 Makefile 时自动生成 Makefile + 链接脚本（含生成标记可重覆盖，用户自维护文件不动）；`vendor_ide`=厂家自研 IDE 无 CLI，走 GUI 编译机制（不参与推断） |
| `project.build_config` | 字符串（如 `Template` / `Debug`） | 自动推断 | 构建配置名（S7b build 消费）：Keil target 名 / IAR configuration 名 / CMake config；缺省取工程内唯一 target/configuration 名，多 target 且未显式配置时报错 |
| `project.flash_offset` | 整数（字节，如 `65536`） | `0` | App 在 Flash 中的重定向偏移（OTA App 场景，相对 Flash 基址）：>0 且非 flat 时 S5b 生成 `sys_port.h` 并在 main.c 首句显式调用 `sys_port_relocate_vector(0x...)`；S7b 链接脚本 `ORIGIN=基址+偏移`、`LENGTH=容量-偏移`；S6/S9 消费同一值做 bin 拼接/烧录地址（config 为唯一权威来源，四处必须一致） |
| `project.flash_tool` | `jlink` / `jflash` / `stlink` / `openocd` / `pyocd` / `vendor_ide` / `null` | `null`（智能推断） | 烧录工具（S9 flash 消费）：缺省按证据链推断（uvoptx 调试器配置 > tool_paths 可用性 + 平台惯例，多候选/零候选/证据工具不可用报错不猜）；`jlink`=J-Link Commander CLI（一期推荐，无需 .jflash 工程文件）；`jflash`/`stlink`/`openocd`/`pyocd` 为二/三/四期演进项；`vendor_ide`=厂家 IDE GUI 烧录（五期，mcu8 平台必须显式配置，不推断）。推断结果与实际探针不符时必须显式配置 |
| `project.flash_config` | 字符串（.jflash 工程路径） | 无 | `.jflash` 工程文件显式路径（`flash_tool=jflash` 时消费，搜索优先级 `--jflash-project` 参数 > 本配置项 > `release/*.jflash` 约定，二期实现） |
| `project.serial` | object | baudrate=`115200`、8N1、encoding=`utf-8`、read_timeout_ms=`200`；port=`null` | S10 串口默认参数，保存在每个项目自己的 `config.json`；端口通常与具体电脑相关，需在 GUI 中选择。GUI 参数可临时覆盖，只有用户明确勾选保存时才更新该项目配置 |
| `project.vendor_ide` | 字符串（如 `fmd_ft`） | 无 | 厂家 IDE 标识：`build_system=vendor_ide` 时必填，用于定位 `skills/build/references/vendor_ide/<标识>.md` 操作指南（mcu8 平台必须显式配置 build_system） |
| `project.vendor_ide_output_dir` | 字符串（如 `Project/Output/`） | 按 vendor 指南推断 | 厂家 IDE 编译输出目录（相对目标工程根）：GUI 编译后 `--collect` 从该目录按 mtime 检测产物 |

> 更换 MCU 时：`layered` / `full` 的 S5b 产物（APP/Port）保持不变，仅重跑 S5a/S5c；
> `flat` 架构因产物与平台耦合，需重跑 S5b。

### 相对路径解析规则

| 路径字段 | 解析基准 |
|---------|---------|
| `schematic_path`、`src` 等项目文件路径 | 项目 config.json 所在目录（项目根） |
| `output_dir` | 目标工程根（`<项目根>/<build_target>/`，缺省 `App`） |
| 以 `platforms/` 开头的路径（如 `datasheet_path`、`svd_path`） | 根目录（embed-ai-assist/） |

### 运行时状态

每个目标工程有自己的 `state.json`（位于 `<项目根>/<build_target>/`），各 Skill 只读写自己负责的字段；
数据量大的产物（网表等）写入目标工程 `outputs/`，state.json 只存指针与统计（指针/数据分离）。

## Skill 清单（规划）

| 编号 | Skill | 层 | 职责 | 状态 |
| :--- | :--- | :--- | :--- | :--- |
| S1 | schematic-reader | 数据输入 | 解析原理图，输出通用网表 | 已实现 |
| S2 | spec-reader | 数据输入 | 功能规格书（md/docx/pdf）→ 结构化需求 spec.json（三段式，S5b 消费） | 已实现 |
| S3 | datasheet-extractor | 数据输入 | 提取 MCU 手册引脚/寄存器/时钟信息 | 已实现 |
| S4 | circuit-investigator | 验证 | 电路覆盖门禁，输出硬件事实 | 已实现 |
| S5a | hardware-initializer | 核心处理 | 平台相关硬件初始化 + 硬件能力清单 | 已实现 |
| S5b | port-contract-and-app | 核心处理 | Port 契约 + APP/协议/驱动（平台无关；S2/S4 均可选降级） | 已实现 |
| S5c | port-implementer | 核心处理 | Port 实现（依赖 S5a 能力清单 + S5b 契约；per-peripheral 增量生成 + code-fix 维护入口） | 已实现 |
| S6 | [firmware-merger](skills/firmware-merger/SKILL.md) | 编译构建 | 合并 Boot 与 APP1 的 BIN，输出镜像、SHA256 清单及 S9 烧录基址 | STM32F103ZET6 首版已完成上板启动验证，可独立运行或通过 S12 调用 |
| S7a | toolchain-setup | 编译构建 | 工具链检测与安装（**可选旁路技能**：已就绪直接 `skipped`；开源工具经用户确认后引导安装并回填 `tool_paths`——全项目唯一 config 写入例外；Keil/IAR/厂家 IDE 仅手动指引） | 已实现（一期：检测跳过 + 手动指引） |
| S7b | build | 编译构建 | 调用工具链编译工程，双机制：CLI（Keil / IAR / GCC Make / CMake，纯 rule；显式 `gcc_make` 无 Makefile 时自动生成 Makefile + 链接脚本）+ GUI（厂家 IDE 无 CLI 时 Agent 发送编译快捷键，如辉芒微/和泰）；必须产出 bin 供 S6 | 已实现（Keil / GCC-Make CLI 全链路实测通过；IAR/CMake/GUI 按演进路径） |
| S8 | unit-test | 编译构建 | 主机侧 C 单元测试：候选模块清单、关键/指定/比例/源码变更范围选择、Agent 用例与 Mock、规则层编译运行和结果报告；测试代码放目标工程 `tests/unit/` | 已实现首版（STM32 示例 10 个模块、39 个用例主机实测通过；另 14 个硬件适配模块需实机验证；候选清单比例为暂定值） |
| S9 | flash | 烧录部署 | 烧录固件到目标板：固件优先级链（`--firmware` > S6 合并固件 > s7b hex > s7b bin；S6 镜像使用合并基址，单独 App BIN 使用 flash_base+offset）→ release/ 发布（SHA256 现场比对，烧的即发布的）→ CLI 烧录 + 日志特征判定；四段式 prepare → flash → analyze（仅失败）→ validate | 已实现（一期：J-Link Commander CLI 全链路实测通过；jflash/stlink/openocd/pyocd/GUI 按演进路径，配置后报错提示） |
| S10 | serial-monitor | 调试监控 | Windows GUI 主入口 + CLI 高级入口；RX-only 采集、实时显示、独立会话落盘 | 已实现并完成硬件闭环实测（COM128；GUI 开始/停止、日志落盘与 validate 校验通过） |
| S11 | log-analyzer | 调试监控 | 提取日志错误、关键运行流程、重复现象和事件顺序；每项结论引用可回查证据 | 初版已实现并完成实测（STM32F103ZET6 串口日志分析报告已生成，证据引用校验通过） |
| S12 | workflow-runner | 编排 | PyQt6 配置命名工作流方案；Agent 按方案执行，GUI 显示各 Skill 进度与耗时 | 初版已实现并完成闭环实测（STM32F103ZET6：构建测试流程 S7b → S8 → S9 → S10 → S11，以及合并验证流程 S6 → S9 → S10 → S11） |

新 Skill 按 `docs/skill_template.md` 模板生成。

### S8 主机单元测试首版

S8 先扫描源码模块候选并选取当前批次；Agent 根据需求、设计和代码在目标工程 `tests/unit/` 写测试与 Mock，规则脚本再编译运行。比例以**候选模块数**为暂定分母，不代表代码覆盖率。每次运行的中文报告和结果在 `outputs/s8/<run_id>/`，该运行目录不纳入版本控制。本批有模块缺测试计划时结果为 `partial`，不能称为全测通过。

```bash
python skills/unit-test/scripts/prepare.py --config examples/<project>/config.json --mode explicit --units app_mode_control,app_env_sensor
python skills/unit-test/scripts/run.py --config examples/<project>/config.json --run-dir examples/<project>/App/outputs/s8/<run_id>
python skills/unit-test/scripts/validate.py --config examples/<project>/config.json --run-dir examples/<project>/App/outputs/s8/<run_id>
```

`prepare.py` 输出实际运行目录。使用 `--mode ratio --ratio 0.10` 可按比例选择；`--max-agent-units` 限制每批需要新编测试的候选数。`changed` 模式目前仅比较源码 SHA256，需提供 `--baseline <旧unit_inventory.json>`。详细约束见 `skills/unit-test/SKILL.md`。

## S5 三分架构（Ports & Adapters）

S5 拆分为三个 Skill，将平台无关的应用逻辑与平台相关的硬件实现分离：

| Skill | 名称 | 平台相关性 | 依赖 |
| :--- | :--- | :--- | :--- |
| S5a | hardware-initializer | 平台相关 | S3 + S4（不依赖 S5b，可并行） |
| S5b | port-contract-and-app | 平台无关 | S2 / S4（均可选降级；不依赖 S5a，可并行） |
| S5c | port-implementer | 平台相关 | S5a + S5b（需两者都完成） |

- **代码/数据分离**：S5a 生成的初始化代码放 `Drivers/BSP/{Src,Inc}`（布局由
  `docs/PROJECT_LAYOUT.md` 解析），硬件能力清单等数据产物放
  `outputs/s5a/`，state.json 只存指针与统计。
- **hardware_capabilities.json**：S5a 输出、S5c 实现 Port 的唯一硬件依据
  （S5c 禁止直接读 S3/S4 数据）。
- **架构分级**：`flat`（8 位 MCU，无 Port 层，`board_init.c`）/ `layered`
  （32 位默认，`hal_init.c`）/ `full`（完整分层）。
- **执行模型（S5a）**：rule 准备 → Agent 生成 → rule 校验。prepare.py 分析硬件事实
  输出任务书 `outputs/s5a/generation_brief.md`（并按 `docs/PROJECT_LAYOUT.md` 创建
  目录骨架），Agent 按任务书亲自编写 `Drivers/BSP/{Src,Inc}` 代码
  （平台 API 从标准外设库头文件确认），validate.py 校验产物并输出能力清单。
  新增硬件平台无需编写适配脚本（数值约束收敛在 `analysis.py` 的 `PLATFORM_INFO`）。

## 环境要求

- Python 3.10+（本机 `C:/Python314/python.exe`，路径配置在根 config.json 的 `tool_paths.python`）
- 依赖：`pip install altium-monkey jsonschema openpyxl pdfplumber pypdf pyserial`（.docx 规格书另需 `python-docx`）

## 芯片资料获取（PDF 不入库）

`platforms/` 下的 SVD 与 SDK 头文件随仓库提供，克隆后即可跑通 S1 → S5a 全链路。
**芯片手册 PDF（数据手册/参考手册）因厂商版权不纳入版本库**（见 `.gitignore`）：

- `STM32F10x_Reference_Manual.pdf`、`GD32F20x 用户手册.pdf` 需自行从 ST / GD 官网下载，
  放回 `platforms/<平台>/datasheets/` 原路径
- 这两个 PDF 对应 config 的 `datasheet_secondary_path`（S3 的兜底数据源）；
  SVD 存在时 S3 优先走 SVD，PDF 缺失不影响主流程
- 8 位平台 `ft61f14x` 为单手册模式（无 SVD/SDK），数据手册 PDF 即 S3 唯一数据源，
  需自行获取后放回 `platforms/ft61f14x/datasheets/`，缺失则 S3 无法提取

## 快速开始

```bash
# 1. 运行 schematic-reader 解析示例工程原理图
python skills/schematic-reader/scripts/parse.py --config examples/stm32f103zet6/config.json

# 2. 运行 datasheet-extractor 提取芯片数据（数据源优先级：SVD > SDK 头文件 > 参考手册 PDF）
python skills/datasheet-extractor/scripts/extract.py --config examples/stm32f103zet6/config.json

# 3. 运行 circuit-investigator 交叉验证（S1 网表 × S3 芯片规格 → 硬件事实报告）
python skills/circuit-investigator/scripts/investigate.py --config examples/stm32f103zet6/config.json

# 3b. 运行 S2 规格书阅读器（可选，与 S3/S4/S5a 可并行；为 S5b 提供 spec 驱动数据。
#     需在项目 config 配置 project.inputs.functional_spec，已配置示例见 gd32f205vet6）
python skills/spec-reader/scripts/prepare.py --config examples/gd32f205vet6/config.json
#    → Agent 按 outputs/s2/generation_brief.md 生成 spec.json + spec_trace.json + uncovered.json
python skills/spec-reader/scripts/validate.py --config examples/gd32f205vet6/config.json
#    （产物：App/state.json 的 spec 字段 + App/outputs/s2/；S5b 消费须后于 S2 收口）

# 4. 运行 S5a prepare（S4 硬件事实 + S3 芯片数据 → Agent 任务书）
python skills/hardware-initializer/scripts/prepare.py --config examples/stm32f103zet6/config.json
#    → Agent 按 outputs/s5a/generation_brief.md 编写 Drivers/BSP/{Src,Inc} 代码（见 S5a SKILL.md）
# 5. 运行 S5a validate（校验 Agent 产物 + 能力清单 + IDE 清单）
python skills/hardware-initializer/scripts/validate.py --config examples/stm32f103zet6/config.json

# 6. 运行 S5b prepare（S2/S4 均可选；输出 Agent 任务书）
python skills/port-contract-and-app/scripts/prepare.py --config examples/stm32f103zet6/config.json
#    → Agent 按 outputs/s5b/generation_brief.md：模块清单确认 → docs/flow/ 流程图
#      → 用户审核 approved → flow_differ 判定 full/incremental/skip → 生成代码
#    （中间校验 flow_validator / flow_differ / diff_range_checker，见 S5b SKILL.md）

# 7. 运行 S5b 终验（产物校验 + state 收口 + IDE 待添加清单，随后 Agent 修复重跑）
python skills/port-contract-and-app/scripts/validate.py --config examples/stm32f103zet6/config.json

# 8. 查看结果
#    examples/stm32f103zet6/App/state.json   -> circuit 字段（S1/S4）/ chip 字段（S3）/ s5a 字段（S5a）/ s5b 字段（S5b）
#    examples/stm32f103zet6/App/outputs/      -> circuit_netlist.json + pin_table.xlsx
#                                                + circuit_facts.json + circuit_facts.xlsx
#    examples/stm32f103zet6/App/outputs/chip_info/ -> pins/registers/clock_tree/peripherals
#                                                 .json + pin_table/register_map.xlsx
#    examples/stm32f103zet6/App/Drivers/BSP/{Src,Inc}/ -> clock/gpio/nvic/uart/... _init.c/h + hal_init.c/h
#    examples/stm32f103zet6/App/outputs/s5a/  -> hardware_capabilities.json（S5c 的唯一硬件依据）
#    examples/stm32f103zet6/App/outputs/s5b/  -> generation_brief.md + port_interface_manifest.json
#                                                + traceability.json + flow_index.json
#    examples/stm32f103zet6/App/docs/flow/    -> Mermaid 流程图（含 .history/ 版本基线）
#    examples/stm32f103zet6/App/App/Src/      -> app_*.c/h + protocol_*.c/h + main.c（S5b 应用层）

# 9. （可选）S7a 工具链检测（已装好工具链可跳过；全就绪时 state.s7a.status=skipped，
#     不安装任何东西；开源工具缺失时经用户确认后引导安装并回填 tool_paths）
python skills/toolchain-setup/scripts/prepare.py --config examples/stm32f103zet6/config.json
#    → 有缺失时 Agent 按 outputs/s7a/install_plan.md 引导安装（商业工具仅手动指引）
python skills/toolchain-setup/scripts/validate.py --config examples/stm32f103zet6/config.json

# 10. S7b 编译（S5a/S5b/S5c 收口后；prepare → build → validate）
python skills/build/scripts/prepare.py --config examples/stm32f103zet6/config.json
python skills/build/scripts/build.py --config examples/stm32f103zet6/config.json
#    → 编译失败时：Agent 读 outputs/s7b/build.log 产出 error_analysis.md，再 validate
python skills/build/scripts/validate.py --config examples/stm32f103zet6/config.json
#    （产物：App/state.json 的 s7a/s7b 字段 + App/outputs/s7b/build_result.json；
#      编译成功生成 .axf/.hex/.bin，bin 供 S6 固件合并消费）
#    GCC 工具链：项目 config 显式 "build_system": "gcc_make" 后同上三步——
#    prepare 自动生成 Makefile + Template.ld（uvprojx 解析），make 编译产出 .elf/.hex/.bin

# 11. S9 烧录（S7b done 之后；项目 config 显式 "flash_tool": "jlink"——本示例 uvoptx
#     调试器证据为 ST-Link 但实际探针为 J-Link，推断结果与实探不符必须显式指定。
#     prepare → flash → validate；直接执行不请求确认，verify+复位缺省开启）
python skills/flash/scripts/prepare.py --config examples/stm32f103zet6/config.json
python skills/flash/scripts/flash.py --config examples/stm32f103zet6/config.json --timeout 120
#    → 烧录失败时：Agent 读 outputs/s9/flash.log + key_lines 对照日志特征表
#      产出 error_analysis.md（四类根因：连接/芯片/固件/工具），再 validate
python skills/flash/scripts/validate.py --config examples/stm32f103zet6/config.json
#    （产物：App/state.json 的 s9 字段 + App/outputs/s9/{flash.log,flash_result.json}；
#      发布目录 <项目根>/release/：固件副本 + flash_cmd.jlink 复烧脚本 +
#      flash_info.json 发布清单——烧的即发布的，可直接交付复烧）
```

> 按步骤 1–11 顺序执行即可生成上述结果文件（`examples/` 的产物按 `.gitignore`
> 现行策略随仓库提供，可对照参考；S5b 步骤 6 需 Agent 参与流程图审核，见 S5b SKILL.md；
> 步骤 9 可选，步骤 10 的编译命令以本机 Keil 为例，构建系统缺省按工程文件自动推断，
> GCC-Make 路线需显式配置且走 Makefile 自动生成分支；步骤 11 需 J-Link 探针实连目标板，
> 烧录工具路径在全局 config.json 的 tool_paths.jlink，未配置时从 jflash 同目录探测）。

S10 是烧录后的可选调试步骤，不自动由 S9 启动，也可单独用于观察设备上电启动日志。Windows 用户双击
`tools/EmbedAI-S10.exe`，选择项目配置、刷新并选择串口，确认参数后点击“开始采集”；如需捕获上电最早期日志，先开始采集，再给目标板上电或复位。点击“停止采集”或关闭窗口会先保存已收到的数据。

每次会话保存在 `<项目根>/<build_target>/outputs/s10/<session_id>/`，包含：`capture.bin`（原始接收字节）、`capture.log`（带主机接收时间和可读文本的 JSONL）及 `session.json`（参数、状态和统计）。停止后可将 `capture.log` 或其他日志文件交给 S11 分析；S10 本身只采集和保存，不解释日志。

S11 可接收 S10 会话目录或其他文本日志。运行 `python skills/log-analyzer/scripts/prepare.py <日志路径或会话目录> --project-config <项目config.json>` 后，由 Agent 根据生成的 `analysis_brief.md` 整理运行流程和错误现象，填写 `analysis.json`、`report.md`，再运行 `validate.py` 校验证据引用。S11 不读代码、不判断根因，也不自动调用修复 Skill。用户确认问题后，可将本模板复制到当前项目的 `docs/` 目录（与 `s5a_design_input.md` 同级），记录预期/实际行为和 S11 evidence ID，再要求 Agent 结合反馈和项目代码选择 S5a/b/c 及其分支。

## 工作流（workflows/）

`workflows/stm32_full_flow.json` 是早期全流程目标态示例，尚不是 S12 的命名方案格式。
S12 初版双击仓库根目录的 `tools/EmbedAI-S12.exe` 打开界面；同目录的 `EmbedAI-S10.exe`
用于串口采集。需要重新打包时运行 `python tools/build_gui.py all`（见 `tools/README.md`）。
用户保存方案并将界面
显示的“执行 S12，配置文件：…”粘贴到当前项目 Agent 对话中。Agent 按
`skills/workflow-runner/SKILL.md` 调用所选 Skill，并通过 `scripts/progress.py` 记录进度；
GUI 的“运行监控”页读取各步耗时。各 Skill 仍可按「快速开始」单独执行。

### STM32F103ZET6 固件合并与启动验证

先分别用 S7b 编译 BootLoader 和 App。示例的 Boot 从 `0x08000000` 启动，APP1 链接到 `0x08004000`。S6 默认读取两个目标最近的成功构建记录，将 `merge.bin` 和 `merge_manifest.json` 写入 `App/outputs/s6/<run_id>/`，并在 App 状态中登记镜像路径与烧录基址。

| 用途 | 执行入口 |
| --- | --- |
| 独立执行 S6 | 在仓库根目录运行 `python skills/firmware-merger/scripts/merge.py --config examples/stm32f103zet6/config.json` |
| 手动选择 BIN 合并 | 双击 `tools/EmbedAI-FirmwareMerge.exe` 选择 Boot、APP1 和输出位置。CLI 参数见 [Windows 工具说明](tools/README.md)。 |
| 用 S12 单独运行 S6 | 使用 [merge-only.json](examples/stm32f103zet6/workflows/merge-only.json)。 |
| 用 S12 验证上板启动 | 使用 [合并-烧录-启动验证.json](examples/stm32f103zet6/workflows/合并-烧录-启动验证.json)。S9 读取 S6 镜像并通过 J-Link 校验，S10 采集串口，S11 分析启动顺序。 |

上板方案预设 COM14、115200、8N1，运行前按本机端口调整 S10 参数。在仓库根目录打开 Agent 后输入：

```text
执行 S12，配置文件：examples/stm32f103zet6/workflows/合并-烧录-启动验证.json
```

STM32F103ZET6 实测中，J-Link 校验通过，复位后串口依次出现 `BOOT: start`、`APP: running` 和三帧环境数据，确认 BootLoader 已跳转至 APP1。三帧数据均带有 `SENSOR_FAULT` 告警，传感器状态仍待排查。

## 许可证

Apache License 2.0，见 [LICENSE](LICENSE)。
