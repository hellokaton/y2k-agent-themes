# 参与贡献

## 本地开发

```bash
git clone https://github.com/hellokaton/y2k-agent-themes.git && cd y2k-agent-themes
python3 -m venv .venv && .venv/bin/pip install pillow
.venv/bin/python skills/y2k-agent-themes/scripts/install.py --build-only     # 下载素材，构建到缓存 dist/
.venv/bin/python skills/y2k-agent-themes/scripts/install.py                  # 构建并装进 T3 Code
```

改完样式重新运行 `install.py`，T3 Code 里切换一次主题就能看到效果。`DEBUG=1` 会打印每套主题的对比度检查。

## 目录

| 路径 | 内容 |
|---|---|
| `skills/y2k-agent-themes/SKILL.md` | 给 AI 助手的安装、升级、配置、排错步骤（`npx skills add` 打包入口） |
| `skills/y2k-agent-themes/scripts/install.sh` / `install.py` | 自包含安装与 `--upgrade` 升级脚本 |
| `skills/y2k-agent-themes/scripts/assets.lock.json` | 安装时要下载的素材清单：固定 commit 的链接 + sha256 |
| `skills/y2k-agent-themes/scripts/src/build.py` | 构建入口：骨架 + 色板 + 雪碧图 → 每套主题一个 `.json` 和一张 `.png` |
| `skills/y2k-agent-themes/scripts/src/skeleton.css` | 所有主题共用的样式骨架，颜色全部走 `--q-*` 变量 |
| `skills/y2k-agent-themes/scripts/src/palettes*.py` | 各套主题的配色 |
| `skills/y2k-agent-themes/scripts/src/extra/`、`zangai/` | 单套主题的专属样式 |
| `skills/y2k-agent-themes/scripts/src/sprite.py` | 把素材按整数倍放大后拼成雪碧图 |
| `skills/y2k-agent-themes/scripts/src/assets-gen/` | 自己画的折叠箭头（`gen_icons.py` 生成） |
| `website/` | 官网展示页（Vite + TypeScript，部署到 Cloudflare Pages） |

## 规则

构建时会自动检查，不通过就报错：

- 每套主题的样式 ≤ 50,000 字符（T3 Code 稳定版的上限）。
- 样式里不能有反斜杠（T3 Code 会丢弃整条规则），`url()` 只能用 `data:`。
- 文字对比度 ≥ 4.5，浅色、深色都要过。

另外请遵守：

- **不要往仓库里提交任何腾讯素材**，截图也不提交。新素材加到 `assets.lock.json`：链接要固定到 commit，并填上 sha256。
- 位图只做整数倍最近邻放大，不做平滑放大。
- T3 Code 的按钮名和状态会随界面语言变化。选择器按一种语言写，`build.py` 里的 `bilingual()` 会补上另一种；用到新的词，把中英文对照加进 `LANG_PAIRS`。
- 不画 T3 Code 没有的按钮，纯装饰的元素加 `pointer-events:none`。

## 提交

- commit 信息用 [Conventional Commits](https://www.conventionalcommits.org/zh-hans/)，比如 `fix(qqfarm): 深色模式收获标签对比度不足`。
- 改了样式的 PR 请附改动前后的截图，浅色、深色各一张（截图贴在 PR 里，不要提交进仓库）。
