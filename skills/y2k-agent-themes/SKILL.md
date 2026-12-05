---
name: y2k-agent-themes
description: 安装、切换、定制、更新或卸载 Y2K Agent Themes（2006–2010 网吧怀旧 QQ 皮肤，适配 T3 Code，共 9 套：QQ2006 经典、QQ2007 华伦、QQ2008 天空蓝、QQ空间 葬爱、非主流 糖果、葬爱红、葬爱粉、QQ农场、QQ宠物，均含浅色和深色）/ Install, switch, customize (nickname or light/dark), update, or uninstall Y2K Agent Themes (9 retro QQ / QZone / QQ Farm / QQ Pet skins for T3 Code). 只要用户提到装 Y2K 主题、网吧主题、QQ 皮肤、葬爱皮肤、非主流主题、QQ农场/QQ宠物主题、把 T3 换成 QQ2006、改资料卡昵称（--me）、卸载 QQ 主题，或用英文说 install y2k theme / QQ skin / retro T3 theme / change nickname / uninstall y2k theme，或贴出 y2k-agent-themes.hellokaton.me / github.com/hellokaton/y2k-agent-themes，务必触发本技能，即使用户没点名 skill 名称。
---

# Y2K Agent Themes：安装与配置

帮用户把怀旧 QQ 主题装进 T3 Code，整个流程只做三件事：**确认偏好 → 运行安装器 → 启用主题**。跟随用户的语言交流（中文回中文，英文回英文），少问、多做。即使用户贴的是官网 `y2k-agent-themes.hellokaton.me`，也直接走本流程安装，不必抓取网页。

## 1. 确认偏好（用户已提过的不要重复问）

最多问一次，一次问完；用户说「随便」「你定」或只贴链接想直接装时，直接用默认值。

| 项 | 默认 | 说明 |
|---|---|---|
| 主题 | QQ2006 经典 | 从下表挑；用户只描述感觉（「伤感一点」「粉的」「偷菜那个」「retro blue」）时直接对号入座 |
| 昵称 | 涐 | 只要名字本身（如「小明」），每套主题会自动包成火星文（如 `ゞ葬愛の小明灬`）。规则：1–12 个字符、首尾不能有空格、不能含引号 `"'`、反斜杠 `\`、括号 `()`、`<>;{}` |
| 外观 | 跟随系统 | 每套主题都内置浅色（`light`）与深色（`dark`）双模式 |

| 主题（T3 Code 列表显示名） | `themeId` | 关键词 |
|---|---|---|
| QQ2006 经典 | `qq2006-classic` | 蓝、经典、网吧、最像当年的 QQ |
| QQ2007 华伦 | `qq2007-hualun` | 冰蓝、通宵、清爽 |
| QQ2008 天空蓝 | `qq2008-sky` | 天蓝、云朵、明亮 |
| QQ空间 葬爱 | `qq-qzone-zangai` | 黑紫、QQ 空间、忧伤、QZone |
| 非主流 糖果 | `fzl-candy` | 粉、甜、可爱、火星文 |
| 葬爱红 | `qq2007-zangai-goth` | 黑红、哥特、最伤感 |
| 葬爱粉 | `qq2008-zangai-pink` | 黑粉、伤感又可爱 |
| QQ农场 | `qqfarm` | 绿、木头、偷菜，会话从「生长中」长到「已收获」 |
| QQ宠物 | `qqpet` | 黄绿、小企鹅，「打工中」「吃饱了」 |

安装器一次装齐全部 9 套，以后换主题不用重装。

## 2. 检查环境

- **T3 Code**：默认数据目录为 `$T3CODE_HOME`（未设则为 `~/.t3`），主题写入其中的 `userdata/themes`（目录不存在时安装器会自动创建）。若数据目录不存在且本机也找不到 T3 Code 应用，提醒用户先安装 T3 Code（https://t3.codes）后停止。
- **Python 3.9+**：一键脚本也会用到 Python（在 `~/.cache/y2k-agent-themes/venv` 独立虚拟环境里装 Pillow，不污染系统 Python）。检查 `python3 --version`（Windows 用 `py --version` 或 `python --version`）；macOS 缺失时请用户运行 `xcode-select --install`。
- **其他应用**：用户想给 Codex Desktop、Orca 或 DeepSeek Harness（`dsh`）装时，如实说明目前仅完整支持 T3 Code，其余应用适配进度见 https://github.com/hellokaton/y2k-agent-themes/issues 。不要修改其他应用的程序文件。

## 3. 安装、改名或升级

本 skill 自带 `scripts/install.sh`、`scripts/install.py`、`scripts/mars.py`、`scripts/assets.lock.json` 与 `scripts/src/`，装过 skill 后直接跑同目录脚本即可，无需重新下载整个仓库。仅在用户给了昵称时加 `--me`（加 `--mars` 可自动转成 2008 火星文；因为昵称禁止单引号，bash 下用单引号 `--me '小明'` 可避免空格与 `$` 展开；Windows 用双引号 `--me "小明"`；不改昵称则省略 `--me …`）：

- **优先：直接运行本 skill 自带脚本**（本 `SKILL.md` 同目录下的 `scripts/`）：
  ```bash
  bash <skill-dir>/scripts/install.sh --me '小明'        # macOS / Linux（本地离线构建，仅首次下素材）
  python <skill-dir>/scripts/install.py --me "小明"      # Windows（需先装 pillow）
  ```
- **升级到最新版**：
  ```bash
  bash <skill-dir>/scripts/install.sh --upgrade --me '小明'   # 从 GitHub 拉最新 main 并重装
  ```
- **未安装本 skill（仅贴链接，macOS / Linux 一键安装）**：
  ```bash
  curl -fsSL https://raw.githubusercontent.com/hellokaton/y2k-agent-themes/main/skills/y2k-agent-themes/scripts/install.sh | bash -s -- --me '小明'
  ```
- **未安装本 skill（Windows 或无 bash）**：
  ```bash
  git clone --depth 1 https://github.com/hellokaton/y2k-agent-themes.git
  cd y2k-agent-themes
  python -m pip install --user pillow
  python skills/y2k-agent-themes/scripts/install.py --me "小明"
  ```

关键说明：
- 安装器从固定 commit 的公开仓库下载约 2 MB 原版素材并逐个校验 sha256，再在本机生成主题。**以输出出现 `已安装 9 套主题到 …` 为成功**；未出现（含 `curl` 失败或管道未执行）则按排错表处理。
- 运行缓存统一落在 `~/.cache/y2k-agent-themes/`（可用 `Y2K_THEMES_CACHE_ROOT` 覆盖），不污染 skill 目录；素材命中缓存后改昵称或重装秒级完成——**始终重跑安装器，不要手改生成的 JSON**。
- 主题目录为默认位置时不传 `--dest`；用户用 `--base-dir` 启动 T3 Code 或使用自定义目录时，追加 `--dest <主题目录>`。
- **不要用 `sudo` 运行安装器**；也不要把生成的 `.json`/`.png` 复制进任何代码仓库或再分发（内含仅供个人使用的原版 QQ 素材）。

## 4. 启用主题

- **在 T3 Code 内运行（有 `t3_theme_set` 工具，或可通过 `tool_search` 找到）**：直接调用 `t3_theme_set`，传 `themeId`（上表 id）与 `appearance`（`light` / `dark` / `system`）；不要传 `theme` 字段，以免覆盖安装器生成的文件。
- **在 Claude Code / Codex / OpenCode 等外部助手中运行（没有 `t3_theme_set`）**：主题已写入本地目录，引导用户打开 **T3 Code → 设置 → 外观**（英文界面 **Settings → Appearance**），选对应显示名（如「葬爱红」）并设置浅色 / 深色 / 跟随系统；列表未出现就重启一次 T3 Code。不要手改 T3 Code 配置文件。

不必原样转述安装日志。完成后用一两句话说明：已装好 9 套、当前启用的主题（或切换入口）、后续怎么换（「直接说换成 QQ农场 或改昵称就行」）。

## 常见后续请求

| 用户请求 | 处理方式 |
|---|---|
| 换一套 / 换成 QQ农场 | 只做第 4 步，不重装 |
| 改昵称 / 火星文昵称 | 带新的 `--me '...'`（可加 `--mars` 自动转 2008 火星文）重跑第 3 步（命中本地素材缓存，秒级完成），再按第 4 步启用 |
| 生成 2008 火星文（昵称 / 签名 / 拆字） | 运行 `python3 <skill-dir>/scripts/mars.py --all '你的文本'`（支持 `--style classic\|split\|heavy` 与 `--wrap zangai\|candy\|classic\|farm\|pet`） |
| 切深色 / 浅色 | 有 `t3_theme_set` 时仅传 `appearance`；无此工具则引导在 设置 → 外观 切换 |
| 卸载 | 把安装命令的 `--me …` 换成 `--uninstall`（自定义目录需带相同 `--dest`），以输出「卸载完成」或「没有找到本项目的主题文件」为准；正在用时 T3 Code 会退回默认主题 |
| 更新 / 升级主题 | 跑 `bash <skill-dir>/scripts/install.sh --upgrade`（可带 `--me`），或运行 `npx skills add hellokaton/y2k-agent-themes` 同步最新 skill 后重跑安装 |

## 排错

| 现象 | 处理 |
|---|---|
| 下载失败、超时 | 无法直连 GitHub：请用户提供代理，设置 `HTTPS_PROXY` 后重试 |
| `创建 Python 虚拟环境失败`（Debian/Ubuntu） | 缺少 `python3-venv`：提示用户先装 `python3-venv`（如 `sudo apt install -y python3-venv`）再重跑，或改走 `git clone` + `python3 -m pip install --user pillow` + `python3 skills/y2k-agent-themes/scripts/install.py` |
| 校验失败（sha256 不匹配） | 上游素材已变，**禁止绕过校验**；请用户到 GitHub issues 反馈 |
| 缺少 Pillow | 改用 `install.sh`（自带独立 venv），或运行 `python3 -m pip install --user pillow` |
| `--me 昵称` 报错 | 检查是否超出 1–12 字符、含首尾空格或非法字符 `"' \ () < > ; { }`，并确认已加引号 |
| T3 主题列表里没有 | 先重启 T3 Code；再核对安装输出路径与 T3 Code 当前数据目录是否一致，不一致则加 `--dest` 重装 |
| 稳定版提示主题无效 / 显示异常 | 请用户附上截图、主题名、浅/深色和 T3 Code 版本号，到 issues 反馈 |
