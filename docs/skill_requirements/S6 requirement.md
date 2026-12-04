# S6 firmware-merger Skill 需求

> 你现在是一位资深嵌入式开发专家，请帮我编写一个 AI Agent Skill。

## 基本信息

- **Skill 名称**：`firmware-merger`（S6）。
- **Skill 用途**：按项目的 Flash 分区把已编译的 Bootloader 和 APP1 两份 BIN 合成为可从 Flash 基址烧录的 `merge.bin`，记录输入来源、地址和文件指纹，供 S9 使用。
- **触发时机**：用户在项目 Agent 中要求合并固件，或 S12 执行已勾选 S6 的方案。正常顺序为两个目标分别完成 S7b → S6 合并 → 按需执行 S9。已有两个构建产物时可单独运行 S6。
- **执行模型**：合并、校验和状态写入均由规则脚本执行。复用仓库 `tools/firmware_merge.py` 的合并逻辑。Windows 用户仍可双击 `tools/EmbedAI-FirmwareMerge.exe` 或通过其 CLI 手动合并。
- **首版范围**：STM32F103ZET6、固定的 Boot + APP1 布局、原始 BIN。APP2 与两个参数区作为布局边界。Bootloader 开发、APP2 切换、OTA 升级协议与参数初始化另行设计。

## 输入

按根 `config.json` → 项目配置的顺序深合并，只读加载。项目根为项目配置所在目录。首版入口选用 App 项目配置；同项目的 `BootLoader/` 和 `App/` 分别提供自己的构建记录。

| 参数或数据 | 来源 | 类型 | 必填 | 说明 |
|---|---|---|---|---|
| `--config` | Skill CLI / Agent | 路径 | 是 | 项目配置，要求 `platform=stm32f103zet6`、`project.build_target=App` |
| `project.flash_offset` | App 项目配置 | 整数，字节 | 是 | 须为 16384（0x4000），加上 Flash 基址后为 APP1 的绝对地址 0x08004000 |
| `output_dir` | 分层配置 | 目录 | 否 | 默认 `outputs/`，归属 App 目标工程 |
| Boot BIN | `BootLoader/state.json → s7b.bin_path` | 路径 | 是 | 默认要求该目标 S7b 为 `done`，相对路径以 BootLoader 目标根解析 |
| APP1 BIN | `App/state.json → s7b.bin_path` | 路径 | 是 | 默认要求该目标 S7b 为 `done`，相对路径以 App 目标根解析 |
| `--boot`、`--app` | 可选 CLI 参数 | 路径 | 否 | 成对提供时覆盖本次两项输入，支持用户已有的 BIN。相对路径按项目配置所在目录解析，清单记录为显式输入，仍执行全部固件校验 |

### STM32F103ZET6 分区约定

下表地址均为绝对地址，结束地址包含在分区内。擦除页为 2 KiB，分区总计 512 KiB。此布局仅适用于本示例。

| 分区 | 起始地址 | 结束地址（含） | 容量 | 本次镜像内容 |
|---|---|---|---:|---|
| Boot | `0x08000000` | `0x08003FFF` | 16 KiB | 放置 Boot BIN，剩余字节填 0xFF |
| APP1 | `0x08004000` | `0x0803D7FF` | 230 KiB | 放置 APP1 BIN，镜像止于其最后一个字节 |
| APP2 | `0x0803D800` | `0x08076FFF` | 230 KiB | 留给后续应用镜像 |
| 应用参数 | `0x08077000` | `0x0807F7FF` | 34 KiB | 保留 |
| OTA 参数 | `0x0807F800` | `0x0807FFFF` | 2 KiB | 保留 |

## 输出

### 写入 state.json（仅 App 目标的 firmware 字段）

| 字段 | 类型 | 说明 |
|---|---|---|
| `firmware.status` | string | `running` / `done` / `failed`。仅全部校验通过才写 `done`，与 S9 现有选择逻辑一致 |
| `firmware.merged_path` | string 或 null | 本次已校验的合并 BIN，相对 App 目标根的 POSIX 路径 |
| `firmware.merged_base_address` | integer 或 null | 合并 BIN 的烧录基址，成功时为 134217728（0x08000000） |
| `firmware.merged_size`、`firmware.merged_sha256` | integer、string 或 null | 成功产物的字节数及 SHA256 |
| `firmware.manifest_path` | string 或 null | 本次合并清单路径 |
| `firmware.error` | string 或 null | 失败时指出输入角色、路径及实际错误，成功为 null |

### 写入 outputs/

- `App/outputs/s6/<run_id>/merge.bin`：文件偏移 0 放 Boot，偏移 0x4000 放 APP1。文件长度严格等于 `16384 + APP1 文件字节数`。
- `App/outputs/s6/<run_id>/merge_manifest.json`：记录平台、布局、运行 ID、输入选择方式、两个输入的路径/字节数/SHA256、实际装载地址、填充区间及填充值、输出基址/字节数/SHA256。路径使用模板规定的 POSIX 风格。清单通过产物 schema 校验后写入。
- 每次运行独立落盘。状态只保存当前结果的指针和摘要，历史成功文件可供追溯。项目根的 `release/` 由 S9 发布。

## Skill 目录结构

```text
skills/firmware-merger/
├── SKILL.md                         # Agent 入口、触发条件及使用方法
├── schemas/
│   ├── input.schema.json            # 项目及双目标输入契约
│   ├── output.schema.json           # state.firmware 契约
│   └── merge_manifest.schema.json   # 合并清单契约
├── scripts/
│   └── merge.py                     # 项目配置、输入解析、调用合并逻辑、校验与收口
├── references/
│   └── flash_layout.md              # 分区表、向量校验及烧录地址约定
└── assets/
    └── merge_manifest.example.json  # 清单示例
```

## 执行步骤

1. 加载配置并校验平台、目标、偏移和输入组合。取得项目当次执行权后更新 `firmware` 为 `running`，清空上一轮的成功指针。同一 App 目标的并发合并不得互相覆盖状态。
2. 按指定方式定位两份 BIN，检查文件可读、相互独立、长度大于 8 字节且各自不超过所在分区容量。拒绝输入输出指向同一文件。默认模式缺少有效构建记录时报告相应目标，不从目录或 `release/` 猜测固件。
3. 读取每份 BIN 的前两个小端 32 位向量。初始 MSP 须 8 字节对齐，且位于 `(0x20000000, 0x20010000]`。复位向量须带 Thumb 位，清除最低位后的地址须落在本份镜像的实际代码范围（从装载地址 + 8 到文件末尾之前）。裸 BIN 的检查只能证明这些向量与预期地址相容；不可据此声称已验证所有链接段或板上启动。
4. 使用与独立 GUI/CLI 相同的合并函数生成临时 BIN。回读检查两个输入切片与原始数据逐字节相同，间隙全为 0xFF，输出长度正确；计算 SHA256。成功发布本次 BIN 和清单后，最后原子更新 `state.firmware` 为 `done`。
5. 失败时清理本次半成品；状态可写时记为 `failed`，成功指针置空，并保留之前运行的历史文件。退出码按模板统一为 0 成功、1 合并或校验失败、2 配置或参数错误。S12 遇到失败停止后续步骤。

### 使用方法

以下第一条为拟实现的 Skill 入口；第二条是现有独立工具的 CLI，可在仓库根目录直接使用。

```bash
python skills/firmware-merger/scripts/merge.py --config examples/stm32f103zet6/config.json

p=examples/stm32f103zet6
tools/EmbedAI-FirmwareMerge.exe --boot "$p/BootLoader/build/Boot.bin" --app "$p/App/build/Template.bin" --out "$p/merge.bin"
```

## 依赖

Python 3.10+、`jsonschema`，以及现有固件合并逻辑。CLI 合并可离线运行；PyQt6 用于 GUI，PyInstaller 用于打包 Windows 工具。板上验收另需 J-Link、目标板和串口。

## 禁止事项

- 项目配置只读。S6 只写 App 的 `firmware` 字段，BootLoader 的 state 和两个目标的 S7b 字段只读。
- 不改写输入 BIN，不自动编译、烧录或触发后续 Skill。GUI 与独立 CLI 手工合并不会把产物登记为一次 S6 成功运行。
- 不向 APP2、应用参数区和 OTA 参数区追加填充或默认数据，不把 App 偏移重复加到合并固件的烧录基址。

## 与现有仓库衔接及验收

| 验收项 | 通过条件 |
|---|---|
| 可离线复现 | 用自建的小型向量有效样本检查精确布局、填充和两段原文。对同一输入，Skill、独立 CLI 和 GUI 输出逐字节一致 |
| 边界与失败 | Boot 恰好 16 KiB、APP1 恰好 230 KiB 时通过；任一多 1 字节、文件缺失、输入互换、栈顶或复位向量非法、磁盘写入失败时给出错误。已有成功后再次失败，S9 不能把旧指针视为本轮 S6 成果 |
| S12 调用 | 以 App 为方案目标，默认从两个 S7b 状态取输入。能独立勾选 S6，也能运行 S6 → S9；验证实际执行顺序，不能仅按编号将 S6 排在本轮 S7b 之前 |
| S9 自动选取 | 在上游构建就绪且未指定 S9 的 `--firmware` 时，S9 选择本轮 `firmware.merged_path`，记录来源 `s6`、基址 0x08000000，发布文件的 SHA256 与 S6 清单一致 |
| 全局状态契约 | 实现时同步 `schemas/state.schema.json` 中旧的 `firmware.merged.path` 说明，与 S9 已识别的 `merged_path`、`merged_base_address` 统一 |
| 实板验收 | 由 S9 校验镜像并复位，S10 在复位前开始监听。依次收到 `BOOT: start`、`APP: running` 并看到 App 周期输出，保留对应烧录记录和串口会话 |

**已有基线（2026-12-04）**：独立工具生成的 STM32 示例 BIN 为 38,708 字节，SHA256 为 `00d88d546e3589879c62debfd8f1d595bbfa63108e4128f7a6a440030cd7bd42`。S9 以显式文件方式烧录并校验通过，COM14（115200、8N1）采集到 Boot、App 启动标记和三帧环境数据。该指纹用于复核当次输入；重新编译后的固件按当次清单验收。正式 S6 的状态写入、S12 编排和 S9 自动选取仍须按上表验证。
