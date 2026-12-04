# 咕咕嘎嘎 AI 小孩鼠标光标套装（Windows）

> 本项目 Fork 自 [WUCEYWE/naiwa-cursors](https://github.com/WUCEYWE/naiwa-cursors)，沿用其 17 状态 Windows 11 鼠标光标规格与五档 `.cur` 标准，全新重制为抖音/B 站热门 **「咕咕嘎嘎」AI 企鹅萌娃** 主题，并补充了一键选大小、恢复默认与全自动母版/打包脚本。

![17 状态总览](./总览.png)

## 特点

- **17 个完整状态**：与 Windows 11「设置 → 辅助功能 → 鼠标指针与触控」全部 17 个指针角色一一对应
- **五档高清不发糊**：每个 `.cur` 内嵌 `32 / 48 / 64 / 128 / 256` 五档 32bpp 图像（含 AND 掩码），热点按档位等比缩放
- **系统实测验证**：全部 17 个 `.cur` 均已通过 Windows 原生 `LoadImageW` 五档加载校验（17/17 PASS）
- **一键安装 + 大小可选**：安装向导内置 `32 / 48 / 64 / 96px` 基准大小选择，也可随时在系统设置里拖动滑块无损调节
- **修复 INF 方案注册**：修复了源仓库 `右键安装.inf` 中 `[Scheme.Reg]` 变量名不匹配的问题
- **附带完整制作流水线**：包含 1024px 透明母版、热点表以及可复现的抠图/打包脚本

## 安装方式（二选一）

### 方式 A：双击脚本一键安装（推荐，支持选大小）
1. 从 [Releases](../../releases) 下载压缩包并解压（或直接克隆本仓库）
2. 双击根目录下的 **`双击安装.bat`**
3. 按提示输入数字选择光标基准大小（推荐 `2` = 48px，2K/4K 屏推荐 `3` = 64px），回车立即生效
4. 光标会自动复制到 `%LOCALAPPDATA%\Microsoft\Windows\Cursors\GugugagaCursors` 并刷新系统指针

### 方式 B：右键 INF 安装
1. 右键 **`右键安装.inf`** → 选择 **安装**
2. 打开「控制面板 → 鼠标 → 指针 → 方案」，选择 **`GugugagaCursors`** → 点击 **确定/应用**

## 调节大小与恢复默认

- **随时微调大小**：按 `Win + R` 输入 `ms-settings:easeofaccess-mousepointer` 回车，拖动「大小」滑块即可（推荐 2～4 档）
- **一键恢复默认**：双击 **`恢复默认光标.bat`** 即可还原 Windows 默认指针和 32px 大小

## 文件说明

| 路径 | 说明 |
| --- | --- |
| `*.cur` | 17 个已通过 `LoadImageW` 验证的多分辨率光标文件 |
| `双击安装.bat` / `install-cursors.ps1` | 一键安装脚本（带基准大小选择） |
| `右键安装.inf` | 右键安装方案注册文件 |
| `恢复默认光标.bat` / `restore-default-cursors.ps1` | 一键恢复 Windows 默认光标 |
| `使用说明.txt` | 离线随包安装与使用说明 |
| `总览.png` | 17 状态视觉总览（红色十字为热点位置，安装后不显示） |
| `cursor_assets/masters/*.png` | 1024px 透明底设计母版 |
| `cursor_assets/character_ref.jpg` | 角色定妆参考图 |
| `manifest.json` / `状态映射表.csv` | 17 状态命名与热点表 |
| `scripts/prepare_assets.py` / `scripts/build_cursors.py` | 母版抠图、热点校准与 `.cur` 打包脚本 |

## 致谢

- 规格设计与初始仓库结构源自 [WUCEYWE/naiwa-cursors](https://github.com/WUCEYWE/naiwa-cursors)
- 角色灵感源自抖音 / B 站热门二次创作迷因「咕咕嘎嘎」AI 企鹅萌娃

## 注意

部分浏览器、游戏和专业软件会自行绘制光标，个别界面不显示系统主题属于软件自身机制，与主题包无关。
