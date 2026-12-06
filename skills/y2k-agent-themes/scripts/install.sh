#!/usr/bin/env bash
# 自包含安装与升级脚本（随 skill 一起安装）：
#   bash scripts/install.sh [--me 小明] [--dest DIR] [--build-only] [--uninstall]
#   bash scripts/install.sh --upgrade [--me 小明]   # 从 GitHub 拉取最新版并重装
set -euo pipefail

REPO="${Y2K_THEMES_REPO:-hellokaton/y2k-agent-themes}"
REF="${Y2K_THEMES_REF:-main}"
HOME_DIR="${XDG_CACHE_HOME:-$HOME/.cache}/y2k-agent-themes"

command -v python3 >/dev/null || { echo "需要 Python 3.9+：macOS 运行 xcode-select --install，Linux 用包管理器装 python3。" >&2; exit 1; }

UPGRADE=0
LIGHT_TARGET=0
NO_PIL_NEEDED=0
EXPECT_TARGET=0
ARGS=()
for arg in "$@"; do
  if [ "$arg" = "--upgrade" ]; then
    UPGRADE=1
  else
    ARGS+=("$arg")
    if [ "$EXPECT_TARGET" -eq 1 ]; then
      case "$arg" in codex|dsh) LIGHT_TARGET=1 ;; esac
      EXPECT_TARGET=0
    elif [ "$arg" = "--target" ]; then
      EXPECT_TARGET=1
    elif [ "$arg" = "--target=codex" ] || [ "$arg" = "--target=dsh" ]; then
      LIGHT_TARGET=1
    fi
    case "$arg" in
      --share|--json|--palette-only|--status|--restore|--uninstall) NO_PIL_NEEDED=1 ;;
    esac
  fi
done

SELF_DIR="$(cd "$(dirname "${BASH_SOURCE[0]:-$0}")" 2>/dev/null && pwd || true)"
if [ "$UPGRADE" -eq 0 ] && [ -n "$SELF_DIR" ] && [ -f "$SELF_DIR/install.py" ] && [ -f "$SELF_DIR/assets.lock.json" ]; then
  SCRIPTS_DIR="$SELF_DIR"
else
  SRC="$HOME_DIR/src"
  TMP_SRC="$HOME_DIR/src.tmp.$$"
  trap 'rm -rf "$TMP_SRC"' EXIT
  mkdir -p "$TMP_SRC"
  echo "下载最新版 $REPO@$REF …"
  curl -fsSL "https://codeload.github.com/$REPO/tar.gz/$REF" | tar -xz --strip-components=1 -C "$TMP_SRC"
  rm -rf "$SRC"
  mv "$TMP_SRC" "$SRC"
  trap - EXIT
  SCRIPTS_DIR="$SRC/skills/y2k-agent-themes/scripts"
fi

export Y2K_THEMES_CACHE_ROOT="${Y2K_THEMES_CACHE_ROOT:-$HOME_DIR}"

if [ "$LIGHT_TARGET" -eq 1 ] && [ "$NO_PIL_NEEDED" -eq 1 ]; then
  exec python3 "$SCRIPTS_DIR/install.py" "${ARGS[@]+"${ARGS[@]}"}"
fi

if [ ! -x "$HOME_DIR/venv/bin/python" ]; then
  if ! python3 -m venv "$HOME_DIR/venv" 2>/dev/null; then
    echo "创建 Python 虚拟环境失败（Debian/Ubuntu 请先安装 python3-venv）。" >&2
    exit 1
  fi
fi
"$HOME_DIR/venv/bin/python" -c "import PIL" 2>/dev/null || "$HOME_DIR/venv/bin/python" -m pip install -q --disable-pip-version-check pillow

exec "$HOME_DIR/venv/bin/python" "$SCRIPTS_DIR/install.py" "${ARGS[@]+"${ARGS[@]}"}"
