# Windows GUI 工具

## STM32F103ZET6 固件合并

双击 `EmbedAI-FirmwareMerge.exe`，依次选择 Boot BIN、APP1 BIN 和保存位置。命令行支持相同的合并操作。在仓库根目录使用 Git Bash 可运行：

```bash
p=examples/stm32f103zet6
tools/EmbedAI-FirmwareMerge.exe --boot "$p/BootLoader/build/Boot.bin" \
  --app "$p/App/build/Template.bin" --out "$p/merge.bin"
```

Boot 占 Flash 首部 16 KiB，APP1 从 `0x08004000` 开始，容量 230 KiB。工具检查两个文件的大小、初始栈指针和复位向量，在 Boot 末尾填充 `0xFF` 至 APP1 起点。镜像结束于 App 最后一个字节，APP2、应用参数和 OTA 参数区均在输出范围之外。

手动验证时以 `0x08000000` 为 BIN 烧录基址，选择按镜像范围擦除并校验。打开串口（115200、8N1）再复位，按顺序观察 `BOOT: start`、`APP: running` 和环境监测日志。

从源码运行可使用 `python tools/firmware_merge.py`，CLI 参数同上。重新打包此工具可在 PowerShell 中执行：

```powershell
python -m PyInstaller --onefile --console --hide-console hide-early --noupx --name EmbedAI-FirmwareMerge --distpath tools --specpath "$env:TEMP/EmbedAIMerge/spec" --workpath "$env:TEMP/EmbedAIMerge/work" tools/firmware_merge.py
```

## S10 与 S12

双击 `EmbedAI-S12.exe` 配置工作流；双击 `EmbedAI-S10.exe` 采集串口日志。两者位于仓库根目录的 `tools/`，会从相邻仓库读取当前项目配置和 Skill 清单。首次启动时选择项目 `config.json`。S12 在对应 Skill 面板配置构建、烧录和串口的项目默认参数；保存方案后将执行指令复制给 Agent。

在 Windows 上重新打包：

```powershell
C:/Python314/python.exe -m pip install pyinstaller PyQt6 jsonschema pyserial
C:/Python314/python.exe tools/build_gui.py all
```

生成文件为 `tools/EmbedAI-S10.exe` 和 `tools/EmbedAI-S12.exe`。构建中间文件在 `.build/pyinstaller/`。exe 与此仓库目录一起使用；移动到其他位置后，程序无法定位仓库根配置和 Skill 清单。两个 exe 随源码提交到 Git，用户检出仓库后可直接双击使用；重新打包后应将更新的 exe 一起提交。
