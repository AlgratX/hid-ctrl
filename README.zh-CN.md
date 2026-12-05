# HID-CTRL

[English](README.md) | 简体中文

[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Platform](https://img.shields.io/badge/platform-Windows%2011-0f1115.svg)](#运行要求)
[![Python](https://img.shields.io/badge/python-3.10%2B-3776ab.svg)](https://www.python.org/downloads/windows/)
[![Tests](https://img.shields.io/badge/tests-19%20passing-22c55e.svg)](tests/)

一个运行在 Windows 11 上的 USB HID 继电器控制小工具，浅色界面、体积轻量。
它按你选定的接口发送原始 HID 输出报文，因此只要厂商公布了闭合／断开字节序列，
任何 HID 继电器板都能用——不需要厂商 SDK、驱动或云端账号。

![HID-CTRL 主界面](docs/screenshot.png)

> 界面目前只有简体中文。仓库名改成了 `hid-ctrl`，但**程序名、可执行文件名
> `HID-CTRL.exe` 和配置目录 `HID-CTRL` 保持不变**，这样升级后已有的设备配置
> 仍能直接读取。

## 功能特性

- **自己选接口。** HID 枚举经常把键盘、鼠标和厂商自定义集合混在一起；列表会
  显示 VID/PID、厂商、产品、接口号和使用页，并且不会自动选中、更不会自动写入。
- **原始十六进制指令。** 闭合与断开都填完整输出报文，设备使用 Report ID 时要把
  ID 字节一起写上。指令在保存前会做格式校验与规范化。
- **手动控制。** 闭合、断开，或单次定时脉冲。
- **周期闭合。** 可设置间隔、每次闭合时长和循环次数（`0` 表示无限）。间隔按
  “上次开始到下次开始”计算，间隔小于闭合时长时界面会拒绝启动。
- **安全退出。** 停止任务、断开连接和关闭程序都会先尝试发送断开指令；该行为
  是一个可以取消勾选的选项。
- **按设备保存配置。** 指令按 VID/PID 保存，下次选中同一设备时自动回填。
- **可读的日志。** 带时间戳的运行日志面板，保留最近 5000 条，只在你已经处于
  底部时自动滚动，也可以一键清空。
- **自适应布局。** 逻辑宽度 ≥1080 时三栏、720–1079 时两栏、更窄时单栏；窗口
  变矮时出现纵向滚动条。

## 运行要求

- Windows 11（Windows 10 大概率可用，但只在 11 上验证过）。
- 64 位 Python 3.10 及以上。**推荐使用 [python.org](https://www.python.org/downloads/windows/)
  的 Python 3.12**——附带的 `setup.bat` 会优先查找 3.12。
- 一块厂商公布了输出报文格式的 USB HID 继电器板。
- 首次安装依赖时需要联网。

运行时依赖只有 `PySide6`（桌面界面）和 `hidapi`（USB HID 访问），都在
`requirements.txt` 里。

## 快速开始

把项目解压或克隆到一个普通文件夹，然后用批处理脚本。脚本输出为英文，支持含
空格的路径，出错时会暂停以便看清报错。

| 脚本 | 作用 |
| --- | --- |
| `start.bat` | 首次运行自动创建 `.venv` 并安装依赖，然后启动程序；之后复用该环境。 |
| `build.bat` | 安装构建依赖、运行测试，产出免 Python 环境的 `dist\HID-CTRL.exe`。 |
| `test.bat` | 运行协议、配置与界面布局测试。 |
| `setup.bat` | 只安装并校验环境，最后无论成败都打印结果并等待按键。 |

如果已有的 `.venv` 坏了（例如移动过目录或升级了 Python），只删掉**这个**
文件夹再运行 `setup.bat`。依赖安装过程的输出记录在 `setup-pip.log`。

必须在 Windows 上构建：PyInstaller 无法交叉编译出 Windows 可执行文件。

### 不用批处理脚本

```bat
py -3.12 -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe main.py
```

也可以作为包安装，使用命令行入口：

```bat
py -3.12 -m pip install .
hid-ctrl
```

## 使用步骤

1. 插上 USB HID 继电器，点击 **刷新设备**，再依据厂商给出的 VID/PID、产品名和
   接口信息选中对应板卡。HID 枚举里会有无关的输入设备，程序不会替你猜。
2. 用十六进制填写完整的闭合与断开输出报文，设备有 Report ID 时要包含该字节
   （设备没有时通常是 `00`）。输入框里的占位符只是格式示例，**不是**通用指令。
3. 保存指令配置，然后连接。连接本身不会发送任何数据。
4. 使用 **闭合继电器**、**断开继电器**、**单次脉冲** 或 **启动循环**。单次脉冲
   使用的是周期面板里的闭合时长；循环次数 `0` 表示无限，间隔不得小于闭合时长。
5. **停止任务并断开** 会取消定时器并发送断开指令。断开连接或退出程序默认也会
   这样做。

## 配置文件

| 项目 | 位置 |
| --- | --- |
| 设备配置与偏好 | `%LOCALAPPDATA%\HID-CTRL\device_profiles.json` |
| 旧版配置（只读取一次，不会修改） | `%LOCALAPPDATA%\HID RELAY\device_profiles.json` |
| 空白模板 | [`config/device_profiles.example.json`](config/device_profiles.example.json) |

配置按 VID/PID 归档，所以同一块板子的两个接口共用一份指令——**连接前请确认
选中的接口和指令**。程序只写入新位置，旧 `HID RELAY` 文件保持原样。

## 硬件与安全边界

- 不同板卡的指令方式不同：有的是输出报文，有的要用特性报文。本项目沿用上游的
  输出报文通道，**不宣称兼容所有 HID 继电器**。
- **没有状态回读。** 界面显示的是“最近一次成功写入的指令”，不是触点实际状态。
- 拔线、休眠、崩溃或断电时，硬件会停在设备固件自己决定的状态。
- 先用不带负载的方式试，绝不要向不认识、不属于自己的 HID 设备发送未知字节。
- 这不是硬实时或安全认证控制器：定时是近似的，调度和 USB 写入都有延迟，单个
  定时器上限约为 23.1 天。

## 项目结构

```text
hid-ctrl/
  main.py
  start.bat / setup.bat / build.bat / test.bat
  hid_ctrl/
    app.py                  程序启动、调色板、图标
    config.py               配置存储与旧版迁移
    backends/               继电器接口抽象、十六进制解析、HID 传输
    ui/                     自适应布局、浅色主题
    assets/                 像素风 logo（PNG、ICO）与箭头图标
  scripts/                  可复现的图标/箭头生成与截图脚本
  config/                   空白配置模板
  docs/                     README 使用的截图
  tests/                    协议、配置与布局测试
  requirements.txt / requirements-dev.txt / pyproject.toml
  NOTICE / LICENSE
```

## 开发与测试

```bat
py -3.12 -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.venv\Scripts\python.exe -m pytest -q
```

测试不依赖硬件：覆盖十六进制指令的解析与非法输入拦截、用桩传输验证 HID 写入
结果处理、配置存储与旧版导入、主题色令牌、随包资源，以及三栏／两栏／单栏的
布局切换。`tests/test_ui.py` 使用 Qt 的 `offscreen` 平台插件运行。

重新生成 README 截图：

```bat
.venv\Scripts\python.exe scripts\screenshot.py
```

它会构建真实的 `MainWindow`（不连接继电器）并以 2 倍缩放写出
`docs/screenshot.png`。

## 许可证

MIT，见 [LICENSE](LICENSE)。本项目在更早的 HID RELAY 代码库（Python / PySide6 /
HID 传输，同一批作者）基础上继续开发；署名说明与第三方许可证见
[NOTICE](NOTICE)。
