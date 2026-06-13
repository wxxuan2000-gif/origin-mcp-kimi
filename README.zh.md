# origin-mcp-kimi

`origin-mcp-kimi` 是针对 **Kimi Code CLI** 优化的
[`origin-mcp`](https://github.com/Ge-Shun/origin-mcp) Fork。它是一个本地
Model Context Protocol (MCP) 服务器，让 AI 助手在 Windows 上通过 OriginLab
的 Python 自动化接口控制 Origin/OriginPro。

本 Fork 增加了**自适应 Origin 路径检测**：自动找到 Origin 内嵌 Python 的
`site-packages` 目录，从而解决「在 Origin 里 `pip install pandas` 成功，但
`import pandas` 仍报 `ModuleNotFoundError: No module named 'pandas'`」的常见问题。

[English](README.md)

## 与上游的区别

| 特性 | `origin-mcp` | `origin-mcp-kimi` |
|---|---|---|
| 自适应 Origin 安装路径 / `site-packages` 检测 | 手动配置 | 自动检测 |
| Kimi Code CLI MCP 配置脚本 | 无 | 内置 |
| 推荐客户端 | 任意 MCP 客户端 | Kimi Code CLI |

核心工具能力（工作表、绘图、分析、导出、模板库等）均继承自上游项目。

## 环境要求

- Windows
- 已安装并授权的 Origin 或 OriginPro
- 当前主要测试目标是 Origin/OriginPro 2026，其他版本暂不保证兼容
- MCP server core 需要 Python 3.10+
- 推荐搭配 [Kimi Code CLI](https://kimi.com/) 使用（其他 MCP 客户端也兼容）

## 安装

1. 克隆本 Fork：

```bash
git clone https://github.com/YOUR_GITHUB_USERNAME/origin-mcp-kimi.git
cd origin-mcp-kimi
```

2. 创建虚拟环境并 editable 安装：

```bash
python -m venv .venv
.venv\Scripts\python.exe -m pip install -e ".[origin,dev]"
```

如果只需要日常使用，`.[origin]` 即可；`dev` extra 用于运行 `pytest` 和 lint。

## Kimi Code CLI 配置

仓库自带配置脚本，会自动把正确的 MCP 服务器条目写入你的 Kimi CLI 配置文件
（`%USERPROFILE%\.kimi\mcp.json`）：

```bash
.venv\Scripts\python.exe scripts\install_kimi_mcp.py
```

写入后的配置大致如下：

```json
{
  "mcpServers": {
    "origin-mcp-kimi": {
      "command": "D:\\path\\to\\origin-mcp-kimi\\.venv\\Scripts\\python.exe",
      "args": ["-m", "origin_mcp"]
    }
  }
}
```

重启 Kimi Code CLI 或重新加载 MCP 服务器列表即可生效。

如需手动编辑 `mcp.json`，把 `command` 改为你的虚拟环境里 `python.exe` 的绝对路径。

## 在 Origin 内启动 bridge

bridge 必须运行在 Origin 自带的内嵌 Python 中，这样 `originpro` 始终在 Origin 的
UI 线程上执行。

### 方式 A：Origin App（推荐）

一次性构建并安装两个 bridge App：

```bash
.venv\Scripts\python.exe scripts\build_origin_app.py --force --install
```

然后在 Origin 的 Command Window 执行：

```labtalk
mkOPX app:="Origin MCP Bridge Start" opx:="%@AD:\BaiduSyncdisk\wxx_note\T0004_Origin\origin-mcp-kimi\build\origin-app\Origin MCP Bridge Start.opx";
mkOPX app:="Origin MCP Bridge Stop" opx:="%@AD:\BaiduSyncdisk\wxx_note\T0004_Origin\origin-mcp-kimi\build\origin-app\Origin MCP Bridge Stop.opx";
```

> 路径中请使用反斜杠 `\` 并加引号。如果命令窗口没有出现 `>>` 提示符，请稍等几秒；
> 若 Origin 卡住，请强制关闭后重试。

将生成的 `.opx` 文件拖入 Origin 完成注册。之后在 Apps 库中点击
**Origin MCP Bridge Start** 启动 bridge，点击 **Origin MCP Bridge Stop** 关闭。

### 方式 B：Origin Python Console（临时 / 排查问题）

打开 Origin 的 **Python Console**，运行：

```python
import runpy
runpy.run_path(r"D:\BaiduSyncdisk\wxx_note\T0004_Origin\origin-mcp-kimi\addon.py", run_name="__main__")
```

请使用你本地 `addon.py` 的绝对路径。看到 `Bridge is running inside Origin.`
提示框即表示启动成功，使用工具期间保持控制台运行。

> 如果粘贴多行代码时报 `SyntaxError: multiple statements found while compiling a single statement`，
> 可把代码包在 `exec("""...""")` 中，或逐行输入。

## 自适应 Origin 路径检测

`origin-mcp-kimi` 会自动在以下常见位置寻找 Origin：

- `C:\Origin`、`C:\Program Files\OriginLab`、`C:\Program Files (x86)\OriginLab`
- `D:\Origin`、`D:\Program Files\OriginLab`、`D:\Program Files (x86)\OriginLab`
- Origin 内嵌 Python 中 `sys.executable` 所在目录

你也可以通过环境变量覆盖自动检测：

- `ORIGIN_INSTALL_DIR` — Origin 安装根目录
- `ORIGIN_EXE` — `Origin64.exe` 或 `Origin.exe` 的完整路径
- `ORIGIN_MCP_SITE_PACKAGES` — 直接指定要使用的 `site-packages` 路径

如果 `pandas` 和 `numpy` 已经可以被导入，则不会修改 `sys.path`。

## 常见问题排查

### Origin 内提示 `No module named 'pandas'`

即使在 Origin 里 `pip install pandas` 显示成功，包也可能被装到
`<Origin>\Lib\site-packages`，而 Origin 的 Python Console 有时不会自动把它加入
`sys.path`。本 Fork 会自动检测并添加该目录。如果仍然失败，可设置：

```bash
set ORIGIN_MCP_SITE_PACKAGES=D:\Origin\Lib\site-packages
```

然后重新启动 bridge。

### Origin Python Console 报 `SyntaxError: multiple statements`

Origin 的 Python Console 有时会拒绝多行粘贴。请使用：

```python
exec("""
import runpy
runpy.run_path(r"D:\\BaiduSyncdisk\\wxx_note\\T0004_Origin\\origin-mcp-kimi\\addon.py", run_name="__main__")
""")
```

### mkOPX 执行后没有 `>>` 提示符

`mkOPX` 可能需要数秒完成。如果 Origin 无响应，请强制关闭 Origin、重新打开后重试，
并确保 App 文件夹路径使用反斜杠。

## 安全性

bridge 默认只监听 `127.0.0.1`，并使用每次会话自动生成的 token 进行鉴权。
请保持握手文件（`%TEMP%\origin-mcp\bridge.json`）仅属主可读。详见上游安全说明。

## 许可证

MIT。见 [LICENSE](LICENSE)。

## 致谢

本 Fork 基于 [`Ge-Shun/origin-mcp`](https://github.com/Ge-Shun/origin-mcp)。
原始 MCP 服务器及全部工具能力的功劳属于上游作者。
