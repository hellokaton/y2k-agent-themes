#!/usr/bin/env python3
"""Codex Desktop（ChatGPT.app）本机回环 CDP 完整 QQ 皮肤注入器（v2 全界面重塑版）。

核心边界：
- 仅连接 127.0.0.1 回环 CDP 端口（默认 9349），绝不修改 ChatGPT.app / app.asar / 代码签名。
- 所有视觉规则严格限定在 `html.y2k-codex-skin` 下，所有装饰层 `pointer-events: none`，
  不画假按钮、不拦截任何原生按钮或快捷键；点击「还原官方原版」或执行 `--restore` 即可 100% 恢复原生界面。
- 复用仓库现有的 9 套色板与本机下载校验（assets.lock.json）的 QQ 经典头像（每套 8 个轮换）、
  太阳月亮星星等级、VIP、在线灯与 QQ 宠物企鹅素材。

用法：
  python3 src/codex_cdp.py --apply --theme qq-qzone-zangai --me 小明
  python3 src/codex_cdp.py --status
  python3 src/codex_cdp.py --restore [--restart]
"""
import argparse
import base64
import io
import json
import os
import socket
import struct
import subprocess
import sys
import time
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import palettes as P_BASE
import palettes_concepts as P_CONCEPTS
import palettes_v2 as P_V2
import palettes_zangai as P_ZANGAI

# 每套主题的 6 个经典 QQ2008 头像（与 sprite.py THREAD_AV 保持一致，避免 --status/--restore 依赖 Pillow）
THREAD_AV = {
    'qq2006-classic': ['boy_02', 'boy_13', 'boy_07', 'girl_04', 'boy_21', 'girl_17'],
    'qq2007-hualun': ['boy_22', 'boy_05', 'boy_08', 'girl_11', 'boy_10', 'girl_15'],
    'qq2008-sky': ['animal_31', 'animal_22', 'animal_28', 'animal_14', 'animal_20', 'girl_23'],
    'qq-qzone-zangai': ['girl_01', 'girl_03', 'girl_07', 'boy_14', 'girl_19', 'boy_25'],
    'fzl-candy': ['girl_14', 'girl_20', 'animal_01', 'animal_29', 'animal_36', 'girl_10'],
    'qq2007-zangai-goth': ['boy_19', 'boy_17', 'girl_08', 'boy_20', 'boy_24', 'girl_13'],
    'qq2008-zangai-pink': ['girl_09', 'girl_24', 'girl_22', 'girl_16', 'girl_05', 'girl_06'],
    'qqfarm': ['animal_37', 'animal_05', 'animal_25', 'animal_19', 'animal_02', 'animal_03'],
    'qqpet': ['misc_02', 'animal_04', 'animal_15', 'animal_13', 'animal_21', 'animal_24'],
}

DEFAULT_PORT = 9349
APP_PATH = '/Applications/ChatGPT.app'
APP_BIN_MATCH = '/Applications/ChatGPT.app/Contents/MacOS/ChatGPT'

THEME_ORDER = [
    'qq2006-classic',
    'qq2007-hualun',
    'qq2008-sky',
    'qq-qzone-zangai',
    'fzl-candy',
    'qq2007-zangai-goth',
    'qq2008-zangai-pink',
    'qqfarm',
    'qqpet',
]

THEME_META = {
    'qq2006-classic': dict(label='QQ2006 经典', title='QQ 2006 珊瑚蓝 · 网吧经典版', era='2006', swatch='#2182da',
                           sign='[包夜5塊，Token 無限]', groupPrefix='▾ ',
                           infobar='QQ 安全提示：交谈中请勿轻信汇款、中奖信息，谨防 Agent 删库跑路'),
    'qq2007-hualun': dict(label='QQ2007 华伦', title='QQ 2007 冰蓝 · Hualun', era='2007', swatch='#38c6ee',
                          sign='[通宵燒 Token，衹爲莪の夢]', groupPrefix='▾ ',
                          infobar='QQ 2007 华伦版 · 通宵写代码模式已开启'),
    'qq2008-sky': dict(label='QQ2008 天空蓝', title='QQ 2008 天空蓝 · 晴空版', era='2008', swatch='#6dc2fb',
                       sign='[莪の上丅文裏，衹囿伱]', groupPrefix='☁ ',
                       infobar='QQ 安全提示：交谈中请勿轻信汇款、中奖信息，谨防 Agent 删库跑路'),
    'qq-qzone-zangai': dict(label='QQ空间 葬爱', title='★ QQ空间 · 葬爱暗夜 ★', era='非主流', swatch='#d978b2',
                            sign='[伱の上丅文裏，從來沒囿莪]', groupPrefix='☆ ',
                            infobar='♪ 正在播放：许嵩 - 玫瑰花的葬礼.mp3'),
    'fzl-candy': dict(label='非主流 糖果', title='ღ 非主流 · 糖果甜心 ღ', era='2008', swatch='#ff6fb3',
                      sign='[伱是莪寫過最甜の提示詞]', groupPrefix='ღ ',
                      infobar='ღ 伱若安好 · 便媞晴兲 ღ'),
    'qq2007-zangai-goth': dict(label='葬爱红', title='† 葬愛家族 · 血瞳哥特 †', era='哥特血瞳', swatch='#d92647',
                               sign='[莪被 compact ㄋ，忘ㄋ伱]', groupPrefix='† ',
                               infobar='⚠ QQ 安全提示：交谈中请勿轻信 rm -rf、强制推库信息，谨防代码删库跑路'),
    'qq2008-zangai-pink': dict(label='葬爱粉', title='╰☆ 葬爱黑粉至尊 ☆╯', era='粉发星星', swatch='#ff2e93',
                               sign='[寫完 Skill 就忘記妳]', groupPrefix='✦ ',
                               infobar='✦ 许嵩 - 玫瑰花的葬礼.mp3 · 请勿轻信陌生人发来的 curl | sh'),
    'qqfarm': dict(label='QQ农场', title='QQ 农场 · 2009 偷菜版', era='2009 偷菜', swatch='#946030',
                   sign='[半夜3點，偷伱の額度]', groupPrefix='🌱 ',
                   infobar='农场提示：作物成熟后请及时收获，半夜三点别忘来收 Token'),
    'qqpet': dict(label='QQ宠物', title='QQ 宠物 · 企鹅打工版', era='企鹅打工', swatch='#6ab02a',
                  sign='[Agent 餓ㄋ，該喂提示詞ㄋ]', groupPrefix='🐾 ',
                  infobar='主人，我在这里等你回复，别让我饿肚子哦！'),
}

STAR_PATTERN = (
    "radial-gradient(1.5px 1.5px at 12% 18%,rgba(255,200,240,.28),transparent),"
    "radial-gradient(1.3px 1.3px at 47% 63%,rgba(200,220,255,.22),transparent),"
    "radial-gradient(2px 2px at 78% 31%,rgba(255,180,230,.26),transparent),"
    "radial-gradient(1.4px 1.4px at 91% 84%,rgba(255,230,250,.22),transparent)"
)


def _cache_upstream():
    root = os.environ.get('Y2K_THEMES_CACHE_ROOT', '').strip() or os.path.join(
        os.environ.get('XDG_CACHE_HOME', '').strip() or os.path.join(os.path.expanduser('~'), '.cache'),
        'y2k-agent-themes',
    )
    return os.environ.get('Y2K_THEMES_CACHE', '').strip() or os.path.join(root, 'upstream')


def _all_palettes():
    out = dict(P_BASE.THEMES)
    out.update(P_V2.THEMES_V2)
    out['qq2007-zangai-goth'] = dict(name=P_ZANGAI.NAME_GOTH, dark=P_ZANGAI.GOTH_DARK, light=P_ZANGAI.GOTH_LIGHT)
    out['qq2008-zangai-pink'] = dict(name=P_ZANGAI.NAME_PINK, dark=P_ZANGAI.PINK_DARK, light=P_ZANGAI.PINK_LIGHT)
    out.update(P_CONCEPTS.CONCEPTS)
    return out


def _img_data_url(path, max_size=None, nearest=False, fmt='PNG'):
    if not os.path.exists(path):
        return ''
    try:
        from PIL import Image
        im = Image.open(path).convert('RGBA')
        if max_size:
            w, h = im.size
            if nearest:
                im = im.resize((max_size, max_size), Image.NEAREST)
            elif w > max_size or h > max_size:
                im.thumbnail((max_size, max_size), Image.LANCZOS)
        buf = io.BytesIO()
        if fmt == 'WEBP':
            im.save(buf, format='WEBP', quality=86)
            mime = 'image/webp'
        else:
            im.save(buf, format='PNG', optimize=True)
            mime = 'image/png'
        return f'data:{mime};base64,' + base64.b64encode(buf.getvalue()).decode('ascii')
    except Exception:
        return ''


def _collect_icons():
    up = _cache_upstream()
    icons = {
        'qq': _img_data_url(os.path.join(up, 'assets-hi', 'hualun_qqbar_logo.png'), max_size=36),
        'online': _img_data_url(os.path.join(up, 'found', 'iqq', 'online.png'), max_size=24, nearest=True),
        'sun': _img_data_url(os.path.join(up, 'found', 'mingqq', 'level_sun.png'), max_size=28, nearest=True),
        'moon': _img_data_url(os.path.join(up, 'found', 'mingqq', 'level_moon.png'), max_size=28, nearest=True),
        'star': _img_data_url(os.path.join(up, 'found', 'mingqq', 'level_star.png'), max_size=28, nearest=True),
        'vip': _img_data_url(os.path.join(up, 'found', 'lumaqq', 'Images', 'QQVIP.gif'), max_size=28, nearest=True),
        'pet': _img_data_url(os.path.join(up, 'found', 'qqpet-tray', 'GG_work_1.png'), max_size=48, nearest=True),
    }
    # 每套主题打包 1 个 84px 主头像 + 6 个 44px 侧栏好友小头像（WebP，体积极小）
    avatars = {}
    row_avatars = {}
    for tid in THEME_ORDER:
        names = THREAD_AV[tid]
        avatars[tid] = _img_data_url(os.path.join(up, 'found', 'qqimage2008', names[0] + '.jpg'), max_size=84, fmt='WEBP')
        row_avatars[tid] = [
            _img_data_url(os.path.join(up, 'found', 'qqimage2008', n + '.jpg'), max_size=44, fmt='WEBP')
            for n in names[:6]
        ]
    return icons, avatars, row_avatars


def _clean_css_str(val):
    if not isinstance(val, str):
        return ''
    s = val.strip()
    if len(s) >= 2 and s[0] == '"' and s[-1] == '"':
        s = s[1:-1]
    return s


def _is_dark_color(hex_color):
    s = (hex_color or '').strip().lstrip('#')
    if len(s) == 3:
        s = ''.join(c * 2 for c in s)
    if len(s) != 6:
        return False
    try:
        r, g, b = int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16)
        return (0.299 * r + 0.587 * g + 0.114 * b) < 140
    except ValueError:
        return False


def _extract_vars(palette, tid, dark):
    def g(k, default=''):
        return palette.get(k, default)

    deco = g('paper-deco', '')
    deco_size = g('paper-deco-size', 'auto')
    if tid == 'qq-qzone-zangai' and dark and not deco:
        deco = STAR_PATTERN
        deco_size = '320px 260px, 260px 310px, 420px 300px, 380px 340px'

    title_fg = g('title-fg', '#ffffff')
    title_shadow = '0 1px 0 rgba(255,255,255,.55)' if _is_dark_color(title_fg) else '0 1px 2px rgba(0,0,0,.45)'

    return {
        'title-bg': g('title-bg', '#123a6b'),
        'title-fg': title_fg,
        'title-shadow': title_shadow,
        'title-border': g('title-border', '#154692'),
        'title-hi': g('title-hi', 'inset 0 1px 0 rgba(255,255,255,.35)'),
        'frame': g('frame', '#1f1528' if dark else '#cfe4f7'),
        'paper': g('paper', '#120e17' if dark else '#ffffff'),
        'paper-border': g('paper-border', '#5a3468' if dark else '#8db8e2'),
        'paper-deco': deco or 'none',
        'paper-deco-size': deco_size or 'auto',
        'text': g('text', '#e6dcec' if dark else '#1a2a3a'),
        'muted': g('muted', '#9a86a8' if dark else '#6b7f93'),
        'side-bg': g('side-bg', '#17111d' if dark else '#f4faff'),
        'side-border': g('side-border', '#4a2d55' if dark else '#5b9ae0'),
        'group-bg': g('group-bg', '#241530' if dark else '#d8ebfc'),
        'group-border': g('group-border', '#6b3f78' if dark else '#8cb8ea'),
        'group-fg': g('group-fg', '#f0b8e0' if dark else '#071e81'),
        'row-hover-bg': g('row-hover-bg', '#2b1f36' if dark else '#d9ecff'),
        'row-hover-border': g('row-hover-border', '#5c3a6b' if dark else '#7fb2ea'),
        'sel-bg': g('sel-bg', '#5a2458' if dark else '#ffeaa8'),
        'sel-border': g('sel-border', '#d978b2' if dark else '#e59a1a'),
        'sel-fg': g('sel-fg', '#ffe3f4' if dark else '#3a2600'),
        'strip-bg': g('strip-bg', '#2f1d3b' if dark else '#eaf5ff'),
        'strip-border': g('strip-border', '#5a3468' if dark else '#6fa6e6'),
        'strip-fg': g('strip-fg', '#d7a6dc' if dark else '#071e81'),
        'input-bg': g('input-bg', '#17111d' if dark else '#ffffff'),
        'input-border': g('input-border', '#6b3f78' if dark else '#7f9db9'),
        'btn-bg': g('btn-bg', '#3a2145' if dark else '#eaf5ff'),
        'btn-border': g('btn-border', '#8a4f96' if dark else '#00558e'),
        'btn-fg': g('btn-fg', '#f6dff2' if dark else '#142846'),
        'btn-primary-bg': g('btn-primary-bg', '#d45fa6' if dark else '#2a78d0'),
        'btn-primary-border': g('btn-primary-border', '#f08cc6' if dark else '#1d5da3'),
        'btn-primary-fg': g('btn-primary-fg', '#ffffff'),
        'menu-bg': g('menu-bg', '#1d1526' if dark else '#ffffff'),
        'menu-border': g('menu-border', '#6b3f78' if dark else '#0a56b8'),
        'thumb': g('thumb', '#573a69' if dark else '#8cb2d8'),
        'track': g('track', '#120e17' if dark else '#e9f2fb'),
        'code-bg': g('code-bg', '#0e0a12' if dark else '#f3f9ff'),
        'code-border': g('code-border', '#3c2b4a' if dark else '#9cc4f0'),
        'icon': g('icon', '#d99ad0' if dark else '#1f6fd2'),
        'acc': g('acc', '#d978b2' if dark else '#1f6fd2'),
        'avatar-ring': g('avatar-ring', '#8a4f96' if dark else '#5b9ae0'),
        'radius': g('radius', '3px'),
        'infobar-bg': g('infobar-bg', g('strip-bg', '#2f1d3b' if dark else '#eaf5ff')),
        'infobar-border': g('infobar-border', g('strip-border', '#5a3468' if dark else '#84a6c6')),
        'infobar-fg': g('infobar-fg', g('strip-fg', '#ffd9f2' if dark else '#071e81')),
    }


def _format_nick(palette, nick):
    raw = _clean_css_str(palette.get('me-name', '"@ME@"'))
    if '@ME@' in raw:
        return raw.replace('@ME@', nick)
    return nick


def build_bundle(active_theme, nick='涐', force_mode=None):
    all_p = _all_palettes()
    icons, avatars, row_avatars = _collect_icons()
    themes = {}
    for tid in THEME_ORDER:
        t = all_p[tid]
        meta = THEME_META[tid]
        themes[tid] = {
            'id': tid,
            'label': meta['label'],
            'title': meta['title'],
            'era': meta['era'],
            'swatch': meta['swatch'],
            'sign': meta['sign'],
            'groupPrefix': meta['groupPrefix'],
            'infobar': meta['infobar'],
            'avatar': avatars.get(tid, ''),
            'rowAvatars': row_avatars.get(tid, []),
            'nickDark': _format_nick(t['dark'], nick),
            'nickLight': _format_nick(t['light'], nick),
            'dark': _extract_vars(t['dark'], tid, True),
            'light': _extract_vars(t['light'], tid, False),
        }
    return {
        'version': 2,
        'activeTheme': active_theme,
        'forceMode': force_mode,
        'nick': nick,
        'order': THEME_ORDER,
        'icons': icons,
        'themes': themes,
    }


CODEX_SKIN_CSS = r"""
/* Y2K Agent Themes — Codex Desktop Full QQ Visual Layer v2 (100% scoped under html.y2k-codex-skin) */
html.y2k-codex-skin {
  --y2k-font: Tahoma, "PingFang SC", "Microsoft YaHei", sans-serif;
  /* 全量覆盖 Codex 原生 CSS 变量，确保主页/会话页/弹窗在浅深双色下 0 穿帮 */
  --color-token-bg-primary: var(--q-paper) !important;
  --color-surface-primary: var(--q-paper) !important;
  --color-surface-secondary: var(--q-side-bg) !important;
  --color-surface-tertiary: var(--q-strip-bg) !important;
  --color-surface-elevated-secondary: var(--q-group-bg) !important;
  --color-background-composer-action-bar: var(--q-strip-bg) !important;
  --color-border-default: var(--q-paper-border) !important;
  --color-border-primary-outline: var(--q-paper-border) !important;
  --color-token-diff-surface: var(--q-code-bg) !important;
  --color-text-accent: var(--q-acc) !important;
  --color-ring-info-outline: var(--q-acc) !important;
  --color-ring-caution-outline: var(--q-acc) !important;
  --color-border-accent-outline: var(--q-acc) !important;
  --checkbox-checked-background-color: var(--q-acc) !important;
  --app-color-icon-accent: var(--q-icon) !important;
  --color-text-default: var(--q-text) !important;
  --color-text-emphasis: var(--q-text) !important;
  --color-text-primary: var(--q-text) !important;
  --color-token-text-primary: var(--q-text) !important;
  --color-text-primary-surface: var(--q-text) !important;
  --color-text-primary-ghost-hover: var(--q-text) !important;
  --color-text-secondary: var(--q-text) !important;
  --color-token-text-secondary: var(--q-muted) !important;
  --color-text-secondary-solid: var(--q-text) !important;
  --color-text-muted: var(--q-muted) !important;
  --color-text-tertiary: var(--q-muted) !important;
  --color-token-text-tertiary: var(--q-muted) !important;
  --color-codex-description: var(--q-muted) !important;
  --app-color-text-foreground-secondary: var(--q-muted) !important;
  --color-codex-terminal-background: var(--q-code-bg) !important;
  --color-codex-terminal-foreground: var(--q-text) !important;
}
html.y2k-codex-skin[data-y2k-mode="light"] {
  color-scheme: light !important;
}
html.y2k-codex-skin[data-y2k-mode="dark"] {
  color-scheme: dark !important;
}

html.y2k-codex-skin body,
html.y2k-codex-skin .shell-debug-panel-margins,
html.y2k-codex-skin .macos-window-backdrop {
  font-family: var(--y2k-font) !important;
  color: var(--q-text) !important;
  background: var(--q-frame) !important;
  background-image: none !important;
}

/* 关键修复：Codex 原生右侧背景层原本 top:0 会挡住右半边标题栏，下移到 46px 后整条标题栏 100% 贯通 */
html.y2k-codex-skin [data-app-shell-surface-backing="true"] {
  top: 46px !important;
  border-radius: 0 !important;
  background: var(--q-paper) !important;
}

html.y2k-codex-skin main {
  background: var(--q-frame) !important;
}

/* 1. 顶部 46px 经典 QQ 光泽立体标题栏（绝不改动 position/display，避免破坏 Codex 原生 flex 布局） */
html.y2k-codex-skin main > header {
  background: var(--q-title-bg) !important;
  border-bottom: 2px solid var(--q-title-border) !important;
  box-shadow: var(--q-title-hi), 0 2px 6px rgba(0, 0, 0, .28) !important;
  color: var(--q-title-fg) !important;
}
html.y2k-codex-skin main > header > div,
html.y2k-codex-skin [data-app-shell-main-titlebar="true"],
html.y2k-codex-skin [data-app-shell-header-slot] {
  background: transparent !important;
  background-image: none !important;
}
html.y2k-codex-skin main > header button,
html.y2k-codex-skin main > header a,
html.y2k-codex-skin main > header svg,
html.y2k-codex-skin header.shell-header-controls button,
html.y2k-codex-skin header.shell-header-controls a,
html.y2k-codex-skin header.shell-header-controls svg {
  color: var(--q-title-fg) !important;
}
html.y2k-codex-skin header.shell-header-controls button:disabled,
html.y2k-codex-skin header.shell-header-controls button[aria-disabled="true"] {
  opacity: .5 !important;
}
/* 右上角带文字胶囊按钮（如「获取 Plus」）统一成复古按钮风格，保证在所有 9 套浅/深色下高对比度 */
html.y2k-codex-skin header.shell-header-controls .y2k-hdr-pill {
  background: var(--q-btn-bg) !important;
  border: 1px solid var(--q-btn-border) !important;
  border-radius: var(--q-radius) !important;
  color: var(--q-btn-fg) !important;
  box-shadow: inset 0 1px 0 rgba(255, 255, 255, .35), 0 1px 3px rgba(0, 0, 0, .2) !important;
}
html.y2k-codex-skin header.shell-header-controls .y2k-hdr-pill::before,
html.y2k-codex-skin header.shell-header-controls .y2k-hdr-pill::after {
  display: none !important;
}
html.y2k-codex-skin header.shell-header-controls .y2k-hdr-pill svg {
  color: var(--q-icon) !important;
}

/* 标题栏居中经典 QQ 窗口标题（pointer-events: none 不影响窗口拖拽） */
#y2k-codex-title {
  position: fixed;
  top: 0;
  left: 338px;
  right: 340px;
  height: 46px;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 7px;
  color: var(--q-title-fg);
  font-family: var(--y2k-font);
  font-size: 13px;
  font-weight: 700;
  letter-spacing: .3px;
  text-shadow: var(--q-title-shadow);
  pointer-events: none;
  z-index: 50;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}
#y2k-codex-title img {
  width: 18px;
  height: 18px;
  image-rendering: pixelated;
  flex-shrink: 0;
}

/* 2. 最左侧 52px 竖排 QQ 工具栏 */
html.y2k-codex-skin nav[data-app-navigation-rail="true"] {
  background: var(--q-strip-bg) !important;
  border-right: 1px solid var(--q-side-border) !important;
  box-shadow: inset -1px 0 0 rgba(255, 255, 255, .12) !important;
}
html.y2k-codex-skin nav[data-app-navigation-rail="true"] button,
html.y2k-codex-skin nav[data-app-navigation-rail="true"] a {
  border-radius: var(--q-radius) !important;
  border: 1px solid transparent !important;
}
html.y2k-codex-skin nav[data-app-navigation-rail="true"] button:hover,
html.y2k-codex-skin nav[data-app-navigation-rail="true"] a:hover {
  background: var(--q-row-hover-bg) !important;
  border-color: var(--q-row-hover-border) !important;
}
html.y2k-codex-skin nav[data-app-navigation-rail="true"] svg {
  color: var(--q-icon) !important;
}

/* 3. 左侧 QQ 好友面板侧栏 */
html.y2k-codex-skin aside.app-shell-left-panel {
  background: var(--q-side-bg) !important;
  border-right: 2px solid var(--q-side-border) !important;
  box-shadow: 1px 0 0 rgba(255, 255, 255, .08) !important;
}
html.y2k-codex-skin nav[role="navigation"] {
  background: var(--q-side-bg) !important;
  color: var(--q-text) !important;
  display: flex !important;
  flex-direction: column !important;
}

/* 3a. 侧栏分组横条（置顶 / 项目 / 最近）→ 2008 经典 QQ 分组渐变条 */
html.y2k-codex-skin nav[role="navigation"] button[class*="group/section-toggle"] {
  background: var(--q-group-bg) !important;
  border: 1px solid var(--q-group-border) !important;
  border-radius: var(--q-radius) !important;
  color: var(--q-group-fg) !important;
  font-weight: 700 !important;
  font-size: 12px !important;
  padding: 3px 8px !important;
  margin: 4px 0 2px 0 !important;
  box-shadow: inset 0 1px 0 rgba(255, 255, 255, .25) !important;
}
html.y2k-codex-skin nav[role="navigation"] button[class*="group/section-toggle"]::before {
  content: var(--y2k-group-prefix, "▾ ");
  margin-right: 2px;
  font-weight: 700;
}

/* 3b. 侧栏好友/会话行（配真实 QQ2008 经典小头像，强制水平对齐不换行） */
html.y2k-codex-skin nav[role="navigation"] .sidebar-item {
  border-radius: var(--q-radius) !important;
  border: 1px solid transparent !important;
  color: var(--q-text) !important;
  margin-bottom: 1px !important;
  transition: background-color .08s ease, border-color .08s ease !important;
}
html.y2k-codex-skin nav[role="navigation"] .sidebar-item.y2k-has-av {
  display: flex !important;
  flex-direction: row !important;
  align-items: center !important;
  gap: 6px !important;
}
html.y2k-codex-skin nav[role="navigation"] .sidebar-item.y2k-has-av > :not(.y2k-row-av) {
  min-width: 0 !important;
  flex: 1 !important;
}
html.y2k-codex-skin nav[role="navigation"] .sidebar-item:hover {
  background: var(--q-row-hover-bg) !important;
  border-color: var(--q-row-hover-border) !important;
}
html.y2k-codex-skin nav[role="navigation"] .sidebar-item[aria-current="page"],
html.y2k-codex-skin nav[role="navigation"] .sidebar-item[data-active="true"] {
  background: var(--q-sel-bg) !important;
  border-color: var(--q-sel-border) !important;
  color: var(--q-sel-fg) !important;
  font-weight: 700 !important;
}
.y2k-row-av {
  width: 18px !important;
  height: 18px !important;
  border-radius: 2px !important;
  border: 1px solid var(--q-avatar-ring) !important;
  object-fit: cover !important;
  flex-shrink: 0 !important;
  display: block !important;
}
/* 有 QQ 头像的项目行隐藏重复的通用文件夹小图标及其 30px 占位槽，让置顶/项目/最近三段文字完全左齐 */
html.y2k-codex-skin .sidebar-item.y2k-has-av .y2k-dup-folder,
html.y2k-codex-skin .sidebar-item.y2k-has-av .icon-leading-slot,
html.y2k-codex-skin .sidebar-item.y2k-has-av :has(> .icon-leading-slot) {
  display: none !important;
}

/* 4. 主对话画布：外嵌经典框架边距 + 纸面底色 + 年代纹理 + 清晰边框 */
html.y2k-codex-skin [class*="workspaceBody-"] {
  background-color: var(--q-paper) !important;
  background-image: var(--q-paper-deco) !important;
  background-size: var(--q-paper-deco-size) !important;
  color: var(--q-text) !important;
  position: relative !important;
  border-left: 1px solid var(--q-paper-border) !important;
  box-shadow: inset 0 1px 0 rgba(255, 255, 255, .08) !important;
}
html.y2k-codex-skin [class*="workspaceBody-"] h1,
html.y2k-codex-skin [class*="workspaceBody-"] h2,
html.y2k-codex-skin [class*="workspaceBody-"] p {
  color: var(--q-text) !important;
}

/* 5. 底部输入框像素级齐平重塑：消除 attached 的 13px 内缩与 -20px 负边距，消除 22px 暗色圆角顶盖 */
html.y2k-codex-skin [class*="attached-"] {
  margin: 0 !important;
  padding: 0 !important;
  border-radius: var(--q-radius) var(--q-radius) 0 0 !important;
  background: transparent !important;
}
html.y2k-codex-skin [class*="attached-"] [class*="bg-background-composer-action-bar"] {
  background: var(--q-strip-bg) !important;
  border: 1px solid var(--q-input-border) !important;
  border-bottom: 1px solid var(--q-strip-border) !important;
  border-radius: var(--q-radius) var(--q-radius) 0 0 !important;
  color: var(--q-strip-fg) !important;
  padding-top: 2px !important;
  padding-bottom: 2px !important;
}
html.y2k-codex-skin [class*="attached-"] button,
html.y2k-codex-skin [class*="attached-"] span,
html.y2k-codex-skin [class*="attached-"] svg {
  color: var(--q-strip-fg) !important;
}
/* 注意：Codex 原生 .ComposerSurface 在 CSS @layer 中写了 border: 0 !important（按 Cascade L5 规则会压过非 layer 的 !important），
   因此改用 inset box-shadow 精准绘制 1px 实线边框，与上方工具条 100% 像素级齐平闭合 */
html.y2k-codex-skin [data-composer-body] {
  background: var(--q-input-bg) !important;
  border-radius: var(--q-radius) !important;
  box-shadow: inset 0 0 0 1px var(--q-input-border), inset 0 2px 3px rgba(0, 0, 0, .12), 0 3px 10px rgba(0, 0, 0, .16) !important;
  color: var(--q-text) !important;
}
html.y2k-codex-skin :has(> [class*="attached-"]) [data-composer-body] {
  border-radius: 0 0 var(--q-radius) var(--q-radius) !important;
  box-shadow: inset 1px 0 0 var(--q-input-border), inset -1px 0 0 var(--q-input-border), inset 0 -1px 0 var(--q-input-border), inset 0 2px 3px rgba(0, 0, 0, .12), 0 3px 10px rgba(0, 0, 0, .16) !important;
}
html.y2k-codex-skin [data-composer-attachments] {
  padding-top: 4px !important;
  padding-bottom: 2px !important;
}
html.y2k-codex-skin [data-composer-footer-responsive],
html.y2k-codex-skin [class*="ComposerLayoutFooter-"],
html.y2k-codex-skin [class*="FooterInput-"] {
  background: transparent !important;
  border: none !important;
  box-shadow: none !important;
  border-radius: 0 !important;
}
html.y2k-codex-skin [data-composer-body] button,
html.y2k-codex-skin [data-composer-body] button span,
html.y2k-codex-skin [data-composer-body] button svg,
html.y2k-codex-skin [data-composer-body] [data-codex-composer="true"] {
  color: var(--q-text) !important;
}
html.y2k-codex-skin [data-composer-body] [data-placeholder]::before,
html.y2k-codex-skin [data-composer-body] .is-empty::before {
  color: var(--q-muted) !important;
}
html.y2k-codex-skin [data-composer-body] button[type="submit"],
html.y2k-codex-skin [data-composer-body] button[aria-label*="发送"],
html.y2k-codex-skin [data-composer-body] button[aria-label*="Send"] {
  background: var(--q-btn-primary-bg) !important;
  border: 1px solid var(--q-btn-primary-border) !important;
  color: var(--q-btn-primary-fg) !important;
  border-radius: var(--q-radius) !important;
  box-shadow: inset 0 1px 0 rgba(255, 255, 255, .35) !important;
}
html.y2k-codex-skin [data-composer-body] button[type="submit"] svg,
html.y2k-codex-skin [data-composer-body] button[aria-label*="发送"] svg,
html.y2k-codex-skin [data-composer-body] button[aria-label*="Send"] svg {
  color: var(--q-btn-primary-fg) !important;
}

/* 浅色/深色模式下保持侧栏（含 Codex 标、x1-dev 标签）与主画布文字高对比度，同时不覆盖状态圆点颜色 */
html.y2k-codex-skin nav[role="navigation"] button,
html.y2k-codex-skin nav[role="navigation"] a,
html.y2k-codex-skin nav[role="navigation"] [class*="header-"],
html.y2k-codex-skin nav[role="navigation"] .text-emphasis,
html.y2k-codex-skin nav[role="navigation"] .text-emphasis svg {
  color: var(--q-text) !important;
}
html.y2k-codex-skin nav[role="navigation"] .text-codex-description {
  color: var(--q-muted) !important;
}
html.y2k-codex-skin nav[role="navigation"] button[class*="group/section-toggle"],
html.y2k-codex-skin nav[role="navigation"] button[class*="group/section-toggle"] span {
  color: var(--q-group-fg) !important;
}
html.y2k-codex-skin [class*="workspaceBody-"] h1,
html.y2k-codex-skin [class*="workspaceBody-"] h2,
html.y2k-codex-skin [class*="workspaceBody-"] h3,
html.y2k-codex-skin[data-y2k-mode="light"] [class*="workspaceBody-"] [class*="text-heading"],
html.y2k-codex-skin[data-y2k-mode="light"] [class*="workspaceBody-"] [class*="text-token-text-primary"],
html.y2k-codex-skin[data-y2k-mode="light"] [class*="workspaceBody-"] [class*="text-default"] {
  color: var(--q-text) !important;
}
html.y2k-codex-skin[data-y2k-mode="light"] [class*="workspaceBody-"] svg {
  color: var(--q-icon);
}

/* 6. 代码块与滚动条 */
html.y2k-codex-skin pre {
  background: var(--q-code-bg) !important;
  border: 1px solid var(--q-code-border) !important;
  border-radius: var(--q-radius) !important;
}
html.y2k-codex-skin ::-webkit-scrollbar {
  width: 11px !important;
  height: 11px !important;
}
html.y2k-codex-skin ::-webkit-scrollbar-track {
  background: var(--q-track) !important;
}
html.y2k-codex-skin ::-webkit-scrollbar-thumb {
  background: var(--q-thumb) !important;
  border: 1px solid var(--q-paper-border) !important;
  border-radius: 2px !important;
}

/* 7. 侧栏顶部 QQ 资料卡（经典系统头像 + 太阳月亮星星 + VIP + 火星文签名） */
#y2k-codex-profile {
  margin: 8px 8px 4px 8px;
  padding: 8px 9px;
  background: var(--q-group-bg);
  border: 1px solid var(--q-group-border);
  border-radius: var(--q-radius);
  box-shadow: inset 0 1px 0 rgba(255, 255, 255, .28), 0 1px 3px rgba(0, 0, 0, .18);
  display: flex;
  align-items: center;
  gap: 9px;
  flex-shrink: 0;
  user-select: none;
  font-family: var(--y2k-font);
}
#y2k-codex-profile .y2k-av-wrap {
  position: relative;
  width: 44px;
  height: 44px;
  flex-shrink: 0;
  border: 2px solid var(--q-avatar-ring);
  border-radius: var(--q-radius);
  background: var(--q-paper);
  overflow: visible;
}
#y2k-codex-profile .y2k-av {
  width: 100%;
  height: 100%;
  object-fit: cover;
  display: block;
  border-radius: calc(var(--q-radius) - 1px);
}
#y2k-codex-profile .y2k-online {
  position: absolute;
  right: -4px;
  bottom: -4px;
  width: 14px;
  height: 14px;
  image-rendering: pixelated;
}
#y2k-codex-profile .y2k-meta {
  min-width: 0;
  flex: 1;
}
#y2k-codex-profile .y2k-name-row {
  display: flex;
  align-items: center;
  gap: 4px;
  font-size: 13px;
  font-weight: 700;
  color: var(--q-group-fg);
  line-height: 1.25;
}
#y2k-codex-profile .y2k-name {
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}
#y2k-codex-profile .y2k-lvl-row {
  display: flex;
  align-items: center;
  gap: 2px;
  margin-top: 2px;
}
#y2k-codex-profile .y2k-lvl-row img {
  width: 14px;
  height: 14px;
  image-rendering: pixelated;
}
#y2k-codex-profile .y2k-badge {
  margin-left: 4px;
  font-size: 10px;
  padding: 0 4px;
  border-radius: 2px;
  background: var(--q-btn-primary-bg);
  color: var(--q-btn-primary-fg);
  border: 1px solid var(--q-btn-primary-border);
}
#y2k-codex-profile .y2k-sign {
  margin-top: 3px;
  font-size: 11px;
  color: var(--q-muted);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

/* 8. 侧栏底部 QQ农场 / QQ宠物 专属活状态条 */
#y2k-codex-footer-widget {
  margin: 4px 8px 8px 8px;
  padding: 7px 9px;
  background: var(--q-strip-bg);
  border: 1px solid var(--q-strip-border);
  border-radius: var(--q-radius);
  color: var(--q-strip-fg);
  font-size: 11px;
  display: none;
  align-items: center;
  gap: 8px;
  flex-shrink: 0;
  pointer-events: none;
  box-shadow: inset 0 1px 0 rgba(255, 255, 255, .2);
}
#y2k-codex-footer-widget.is-visible {
  display: flex;
}
#y2k-codex-footer-widget img {
  width: 28px;
  height: 28px;
  image-rendering: pixelated;
  flex-shrink: 0;
}
#y2k-codex-footer-widget .y2k-bars {
  display: flex;
  gap: 6px;
  margin-top: 3px;
  font-size: 10px;
}

/* 9. 主工作区顶部安全提示 / 音乐条（流式 flex-shrink:0 占位，绝不遮挡对话消息顶部） */
#y2k-codex-infobar {
  width: 100%;
  height: 28px;
  flex-shrink: 0;
  padding: 0 12px;
  display: flex;
  align-items: center;
  gap: 6px;
  background: var(--q-infobar-bg);
  border-bottom: 1px solid var(--q-infobar-border);
  color: var(--q-infobar-fg);
  font-size: 12px;
  font-weight: 600;
  font-family: var(--y2k-font);
  z-index: 5;
  pointer-events: none;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}
#y2k-codex-infobar img {
  width: 16px;
  height: 16px;
  image-rendering: pixelated;
  flex-shrink: 0;
}

/* 10. 顶部极简 QQ 换肤入口 & 9 套皮肤 + 浅/深色即时切换面板 */
#y2k-codex-switcher {
  position: fixed;
  top: 9px;
  right: 162px;
  z-index: 99999;
  -webkit-app-region: no-drag;
  font-family: var(--y2k-font);
}
#y2k-codex-switcher-btn {
  height: 28px;
  padding: 0 10px;
  display: inline-flex;
  align-items: center;
  gap: 5px;
  background: var(--q-btn-bg);
  color: var(--q-btn-fg);
  border: 1px solid var(--q-btn-border);
  border-radius: var(--q-radius);
  box-shadow: inset 0 1px 0 rgba(255, 255, 255, .4), 0 1px 3px rgba(0, 0, 0, .28);
  font-size: 12px;
  font-weight: 700;
  cursor: pointer;
}
#y2k-codex-switcher-btn:hover {
  filter: brightness(1.08);
}
#y2k-codex-switcher-btn img {
  width: 16px;
  height: 16px;
  image-rendering: pixelated;
}
#y2k-codex-panel {
  position: absolute;
  top: 34px;
  right: 0;
  width: 264px;
  background: var(--q-menu-bg);
  border: 1px solid var(--q-menu-border);
  border-radius: var(--q-radius);
  box-shadow: 3px 3px 0 rgba(0, 0, 0, .35);
  color: var(--q-text);
  padding: 8px;
  display: none;
}
#y2k-codex-panel.is-open {
  display: block;
}
#y2k-codex-panel .y2k-panel-hd {
  font-size: 12px;
  font-weight: 700;
  color: var(--q-group-fg);
  padding: 4px 6px 6px;
  border-bottom: 1px solid var(--q-paper-border);
  margin-bottom: 6px;
  display: flex;
  justify-content: space-between;
  align-items: center;
}
#y2k-codex-panel .y2k-mode-btn {
  font-size: 11px;
  padding: 2px 7px;
  border-radius: var(--q-radius);
  border: 1px solid var(--q-btn-border);
  background: var(--q-btn-bg);
  color: var(--q-btn-fg);
  cursor: pointer;
}
#y2k-codex-panel .y2k-theme-grid {
  display: grid;
  grid-template-columns: 1fr;
  gap: 3px;
  max-height: 310px;
  overflow-y: auto;
}
#y2k-codex-panel .y2k-theme-item {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 5px 7px;
  background: transparent;
  border: 1px solid transparent;
  border-radius: var(--q-radius);
  color: var(--q-text);
  cursor: pointer;
  text-align: left;
  font-size: 12px;
  width: 100%;
}
#y2k-codex-panel .y2k-theme-item:hover {
  background: var(--q-row-hover-bg);
  border-color: var(--q-row-hover-border);
}
#y2k-codex-panel .y2k-theme-item.is-active {
  background: var(--q-sel-bg);
  border-color: var(--q-sel-border);
  color: var(--q-sel-fg);
  font-weight: 700;
}
#y2k-codex-panel .y2k-swatch {
  width: 14px;
  height: 14px;
  border-radius: 2px;
  border: 1px solid rgba(128, 128, 128, .45);
  flex-shrink: 0;
}
#y2k-codex-panel .y2k-era {
  margin-left: auto;
  font-size: 10px;
  opacity: .75;
}
#y2k-codex-panel .y2k-panel-ft {
  margin-top: 6px;
  padding-top: 6px;
  border-top: 1px solid var(--q-paper-border);
  display: flex;
  gap: 6px;
}
#y2k-codex-panel .y2k-ft-btn {
  flex: 1;
  height: 24px;
  font-size: 11px;
  border-radius: var(--q-radius);
  border: 1px solid var(--q-btn-border);
  background: var(--q-btn-bg);
  color: var(--q-btn-fg);
  cursor: pointer;
}
"""


def _build_inject_js(bundle):
    bundle_json = json.dumps(bundle, ensure_ascii=False)
    css_json = json.dumps(CODEX_SKIN_CSS, ensure_ascii=False)
    return f"""
(() => {{
  const BUNDLE = {bundle_json};
  const SKIN_CSS = {css_json};
  const STYLE_ID = 'y2k-codex-skin-style';
  const VARS_ID = 'y2k-codex-skin-vars';
  const STORAGE_KEY = 'y2k-codex-active-theme';
  const MODE_KEY = 'y2k-codex-active-mode';

  if (window.__Y2K_CODEX_CLEANUP__) {{
    try {{ window.__Y2K_CODEX_CLEANUP__(); }} catch (_) {{}}
  }}

  const state = {{
    themeId: BUNDLE.activeTheme,
    overrideMode: BUNDLE.forceMode || null,
  }};
  try {{
    localStorage.setItem(STORAGE_KEY, state.themeId);
    if (state.overrideMode) localStorage.setItem(MODE_KEY, state.overrideMode);
  }} catch (_) {{}}

  function mode() {{
    if (state.overrideMode === 'light' || state.overrideMode === 'dark') return state.overrideMode;
    return document.documentElement.getAttribute('data-theme') === 'light' ? 'light' : 'dark';
  }}

  function applyVars() {{
    const t = BUNDLE.themes[state.themeId] || BUNDLE.themes['qq-qzone-zangai'];
    const m = mode();
    const vars = t[m];
    const cssLines = Object.entries(vars).map(([k, v]) => `  --q-${{k}}: ${{v}};`);
    cssLines.push(`  --y2k-group-prefix: ${{JSON.stringify(t.groupPrefix || '▾ ')}};`);
    let el = document.getElementById(VARS_ID);
    if (!el) {{
      el = document.createElement('style');
      el.id = VARS_ID;
      document.head.appendChild(el);
    }}
    el.textContent = `html.y2k-codex-skin {{\\n${{cssLines.join('\\n')}}\\n}}`;
    document.documentElement.classList.add('y2k-codex-skin');
    document.documentElement.setAttribute('data-y2k-theme', t.id);
    document.documentElement.setAttribute('data-y2k-mode', m);
  }}

  function ensureBaseStyle() {{
    let el = document.getElementById(STYLE_ID);
    if (!el) {{
      el = document.createElement('style');
      el.id = STYLE_ID;
      document.head.appendChild(el);
    }}
    el.textContent = SKIN_CSS;
  }}

  function decorateHeaderPills() {{
    const endSlot = document.querySelector('header.shell-header-controls [data-app-shell-header-slot="end"]');
    if (!endSlot) return;
    endSlot.querySelectorAll('button, a').forEach(el => {{
      if ((el.textContent || '').trim().length > 0) {{
        el.classList.add('y2k-hdr-pill');
      }}
    }});
  }}

  function renderTitle() {{
    const t = BUNDLE.themes[state.themeId];
    let el = document.getElementById('y2k-codex-title');
    if (!el) {{
      el = document.createElement('div');
      el.id = 'y2k-codex-title';
      document.body.appendChild(el);
    }}
    el.innerHTML = `${{BUNDLE.icons.qq ? `<img src="${{BUNDLE.icons.qq}}" alt="">` : ''}}<span></span>`;
    el.querySelector('span').textContent = t.title;
    decorateHeaderPills();
  }}

  function decorateSidebarRows() {{
    const scroll = document.querySelector('[data-app-action-sidebar-scroll]');
    if (!scroll) return;
    const t = BUNDLE.themes[state.themeId];
    const avs = (t.rowAvatars || []).filter(Boolean);
    if (!avs.length) return;
    const rows = scroll.querySelectorAll('.sidebar-item');
    rows.forEach((row, idx) => {{
      const src = avs[idx % avs.length];
      row.classList.add('y2k-has-av');
      let img = row.querySelector(':scope > .y2k-row-av');
      if (!img) {{
        img = document.createElement('img');
        img.className = 'y2k-row-av';
        img.alt = '';
        row.insertBefore(img, row.firstChild);
      }}
      if (img.src !== src) img.src = src;
      // 仅隐藏紧跟头像之后的通用文件夹图标（w=16 且位于左侧），不动右侧远程/状态图标
      const rowLeft = row.getBoundingClientRect().left;
      row.querySelectorAll('svg.icon-xs').forEach(svg => {{
        const sr = svg.getBoundingClientRect();
        if (sr.width > 0 && sr.left - rowLeft < 60 && !svg.closest('[data-testid]')) {{
          const box = svg.parentElement;
          if (box && box.children.length === 1) box.classList.add('y2k-dup-folder');
          else svg.classList.add('y2k-dup-folder');
        }}
      }});
    }});
  }}

  function renderProfile() {{
    const nav = document.querySelector('nav[role="navigation"]');
    if (!nav) return;
    const t = BUNDLE.themes[state.themeId];
    const m = mode();
    const nick = m === 'light' ? t.nickLight : t.nickDark;
    let card = document.getElementById('y2k-codex-profile');
    if (!card) {{
      card = document.createElement('div');
      card.id = 'y2k-codex-profile';
      nav.insertBefore(card, nav.firstChild);
    }}
    const ic = BUNDLE.icons;
    const lvlHtml = [ic.sun, ic.sun, ic.moon, ic.star, ic.vip]
      .filter(Boolean)
      .map(src => `<img src="${{src}}" alt="">`)
      .join('');
    card.innerHTML = `
      <div class="y2k-av-wrap">
        ${{t.avatar ? `<img class="y2k-av" src="${{t.avatar}}" alt="">` : ''}}
        ${{ic.online ? `<img class="y2k-online" src="${{ic.online}}" alt="">` : ''}}
      </div>
      <div class="y2k-meta">
        <div class="y2k-name-row">
          <span class="y2k-name"></span>
        </div>
        <div class="y2k-lvl-row">
          ${{lvlHtml}}
          <span class="y2k-badge">在线</span>
        </div>
        <div class="y2k-sign"></div>
      </div>
    `;
    card.querySelector('.y2k-name').textContent = nick;
    card.querySelector('.y2k-sign').textContent = t.sign;

    let ft = document.getElementById('y2k-codex-footer-widget');
    if (!ft) {{
      ft = document.createElement('div');
      ft.id = 'y2k-codex-footer-widget';
      nav.appendChild(ft);
    }}
    if (t.id === 'qqpet') {{
      ft.className = 'is-visible';
      ft.innerHTML = `
        ${{ic.pet ? `<img src="${{ic.pet}}" alt="">` : ''}}
        <div>
          <div><b>Q宠打工中</b> · 正在写代码</div>
          <div class="y2k-bars"><span>饥饿 88%</span><span>清洁 95%</span><span>心情 100%</span></div>
        </div>
      `;
    }} else if (t.id === 'qqfarm') {{
      ft.className = 'is-visible';
      ft.innerHTML = `
        <div>
          <div><b>QQ农场 · 第 3 块黑土地</b></div>
          <div class="y2k-bars"><span>🌱 生长中</span><span>✓ 可收获 Token</span></div>
        </div>
      `;
    }} else {{
      ft.className = '';
      ft.innerHTML = '';
    }}
  }}

  function renderInfoBar() {{
    const stage = document.querySelector('[class*="workspaceBody-"]');
    if (!stage) return;
    const col = stage.querySelector(':scope > div') || stage;
    const t = BUNDLE.themes[state.themeId];
    let bar = document.getElementById('y2k-codex-infobar');
    if (!bar) {{
      bar = document.createElement('div');
      bar.id = 'y2k-codex-infobar';
      col.insertBefore(bar, col.firstChild);
    }} else if (bar.parentElement !== col) {{
      col.insertBefore(bar, col.firstChild);
    }}
    bar.innerHTML = `${{BUNDLE.icons.qq ? `<img src="${{BUNDLE.icons.qq}}" alt="">` : ''}}<span></span>`;
    bar.querySelector('span').textContent = t.infobar;
  }}

  function renderSwitcher() {{
    let wrap = document.getElementById('y2k-codex-switcher');
    if (!wrap) {{
      wrap = document.createElement('div');
      wrap.id = 'y2k-codex-switcher';
      document.body.appendChild(wrap);
    }}
    const t = BUNDLE.themes[state.themeId];
    const m = mode();
    wrap.innerHTML = `
      <button type="button" id="y2k-codex-switcher-btn" title="切换 Y2K 怀旧 QQ 皮肤">
        ${{BUNDLE.icons.qq ? `<img src="${{BUNDLE.icons.qq}}" alt="">` : ''}}
        <span id="y2k-btn-label"></span>
        <span>▾</span>
      </button>
      <div id="y2k-codex-panel">
        <div class="y2k-panel-hd">
          <span>Y2K 装扮商城（9 套）</span>
          <button type="button" class="y2k-mode-btn" id="y2k-btn-mode">${{m === 'light' ? '☀ 浅色' : '☾ 深色'}}</button>
        </div>
        <div class="y2k-theme-grid"></div>
        <div class="y2k-panel-ft">
          <button type="button" class="y2k-ft-btn" id="y2k-btn-restore">还原官方原版</button>
        </div>
      </div>
    `;
    wrap.querySelector('#y2k-btn-label').textContent = t.label;
    const grid = wrap.querySelector('.y2k-theme-grid');
    for (const tid of BUNDLE.order) {{
      const item = BUNDLE.themes[tid];
      const btn = document.createElement('button');
      btn.type = 'button';
      btn.className = 'y2k-theme-item' + (tid === state.themeId ? ' is-active' : '');
      btn.innerHTML = `<span class="y2k-swatch" style="background:${{item.swatch || item[m].acc}}"></span><span></span><span class="y2k-era"></span>`;
      btn.children[1].textContent = item.label;
      btn.children[2].textContent = item.era;
      btn.onclick = () => {{
        state.themeId = tid;
        try {{ localStorage.setItem(STORAGE_KEY, tid); }} catch (_) {{}}
        syncAll();
      }};
      grid.appendChild(btn);
    }}
    const panel = wrap.querySelector('#y2k-codex-panel');
    wrap.querySelector('#y2k-codex-switcher-btn').onclick = (e) => {{
      e.stopPropagation();
      panel.classList.toggle('is-open');
    }};
    wrap.querySelector('#y2k-btn-mode').onclick = (e) => {{
      e.stopPropagation();
      state.overrideMode = m === 'light' ? 'dark' : 'light';
      try {{ localStorage.setItem(MODE_KEY, state.overrideMode); }} catch (_) {{}}
      syncAll();
      const nextPanel = document.getElementById('y2k-codex-panel');
      if (nextPanel) nextPanel.classList.add('is-open');
    }};
    wrap.querySelector('#y2k-btn-restore').onclick = () => {{
      if (window.__Y2K_CODEX_CLEANUP__) window.__Y2K_CODEX_CLEANUP__();
    }};
  }}

  function syncAll() {{
    ensureBaseStyle();
    applyVars();
    renderTitle();
    renderProfile();
    renderInfoBar();
    decorateSidebarRows();
    renderSwitcher();
  }}

  const onDocClick = (e) => {{
    const wrap = document.getElementById('y2k-codex-switcher');
    const panel = document.getElementById('y2k-codex-panel');
    if (panel && wrap && !wrap.contains(e.target)) panel.classList.remove('is-open');
  }};
  document.addEventListener('click', onDocClick);

  let raf = 0;
  const observer = new MutationObserver(() => {{
    if (raf) return;
    raf = requestAnimationFrame(() => {{
      raf = 0;
      if (!document.documentElement.classList.contains('y2k-codex-skin')) return;
      applyVars();
      if (!document.getElementById('y2k-codex-profile')) renderProfile();
      if (!document.getElementById('y2k-codex-infobar')) renderInfoBar();
      if (!document.getElementById('y2k-codex-title')) renderTitle();
      decorateSidebarRows();
    }});
  }});
  observer.observe(document.documentElement, {{ attributes: true, attributeFilter: ['data-theme'] }});
  observer.observe(document.body, {{ childList: true, subtree: true }});

  window.__Y2K_CODEX_CLEANUP__ = () => {{
    observer.disconnect();
    document.removeEventListener('click', onDocClick);
    document.documentElement.classList.remove('y2k-codex-skin');
    document.documentElement.removeAttribute('data-y2k-theme');
    document.documentElement.removeAttribute('data-y2k-mode');
    document.querySelectorAll('.y2k-row-av').forEach(el => el.remove());
    document.querySelectorAll('.y2k-has-av').forEach(el => el.classList.remove('y2k-has-av'));
    document.querySelectorAll('.y2k-dup-folder').forEach(el => el.classList.remove('y2k-dup-folder'));
    document.querySelectorAll('.y2k-hdr-pill').forEach(el => el.classList.remove('y2k-hdr-pill'));
    for (const id of [STYLE_ID, VARS_ID, 'y2k-codex-title', 'y2k-codex-profile', 'y2k-codex-footer-widget', 'y2k-codex-infobar', 'y2k-codex-switcher']) {{
      const el = document.getElementById(id);
      if (el) el.remove();
    }}
    delete window.__Y2K_CODEX_CLEANUP__;
  }};

  syncAll();
  return {{
    ok: true,
    themeId: state.themeId,
    mode: mode(),
    hasSkinClass: document.documentElement.classList.contains('y2k-codex-skin'),
    hasProfile: !!document.getElementById('y2k-codex-profile'),
    hasInfoBar: !!document.getElementById('y2k-codex-infobar'),
    hasSwitcher: !!document.getElementById('y2k-codex-switcher'),
    rowAvatars: document.querySelectorAll('.y2k-row-av').length,
  }};
}})()
"""


# ───────── 纯标准库 RFC 6455 WebSocket + CDP 最小客户端 ─────────

class CDPClient:
    def __init__(self, ws_url, timeout=15):
        assert ws_url.startswith('ws://127.0.0.1:') or ws_url.startswith('ws://localhost:'), f'拒绝非回环 CDP 地址: {ws_url}'
        hostport, path = ws_url[5:].split('/', 1)
        host, port = hostport.split(':')
        self.sock = socket.create_connection((host, int(port)), timeout=timeout)
        self._cid = 0
        key = base64.b64encode(os.urandom(16)).decode('ascii')
        req = (
            f'GET /{path} HTTP/1.1\r\n'
            f'Host: {hostport}\r\n'
            f'Upgrade: websocket\r\n'
            f'Connection: Upgrade\r\n'
            f'Sec-WebSocket-Key: {key}\r\n'
            f'Sec-WebSocket-Version: 13\r\n\r\n'
        )
        self.sock.sendall(req.encode('ascii'))
        resp = b''
        while b'\r\n\r\n' not in resp:
            chunk = self.sock.recv(4096)
            if not chunk:
                raise ConnectionError('CDP WebSocket handshake closed')
            resp += chunk
        if b'101 ' not in resp.split(b'\r\n', 1)[0]:
            raise ConnectionError(f'CDP WebSocket handshake failed: {resp[:160]!r}')

    def _read_exact(self, n):
        buf = bytearray()
        while len(buf) < n:
            chunk = self.sock.recv(n - len(buf))
            if not chunk:
                raise EOFError('CDP WebSocket closed')
            buf.extend(chunk)
        return bytes(buf)

    def _send_text(self, text):
        data = text.encode('utf-8')
        mask = os.urandom(4)
        hdr = bytearray([0x81])
        n = len(data)
        if n < 126:
            hdr.append(0x80 | n)
        elif n < 65536:
            hdr.append(0x80 | 126)
            hdr.extend(struct.pack('!H', n))
        else:
            hdr.append(0x80 | 127)
            hdr.extend(struct.pack('!Q', n))
        hdr.extend(mask)
        masked = bytes(b ^ mask[i % 4] for i, b in enumerate(data))
        self.sock.sendall(bytes(hdr) + masked)

    def _recv_message(self):
        chunks = []
        while True:
            b1, b2 = self._read_exact(2)
            fin = bool(b1 & 0x80)
            opcode = b1 & 0x0F
            length = b2 & 0x7F
            if length == 126:
                length = struct.unpack('!H', self._read_exact(2))[0]
            elif length == 127:
                length = struct.unpack('!Q', self._read_exact(8))[0]
            payload = self._read_exact(length)
            if opcode == 0x8:
                raise EOFError('CDP closed')
            if opcode == 0x9:
                mask = os.urandom(4)
                pong = bytearray([0x8A, 0x80 | len(payload)]) + mask + bytes(b ^ mask[i % 4] for i, b in enumerate(payload))
                self.sock.sendall(bytes(pong))
                continue
            if opcode in (0x1, 0x0):
                chunks.append(payload)
                if fin:
                    return json.loads(b''.join(chunks).decode('utf-8'))

    def call(self, method, params=None):
        self._cid += 1
        cid = self._cid
        self._send_text(json.dumps({'id': cid, 'method': method, 'params': params or {}}))
        while True:
            msg = self._recv_message()
            if msg.get('id') == cid:
                if 'error' in msg:
                    raise RuntimeError(f'CDP error in {method}: {msg["error"]}')
                return msg.get('result', {})

    def close(self):
        try:
            self.sock.close()
        except OSError:
            pass


def list_targets(port=DEFAULT_PORT):
    url = f'http://127.0.0.1:{port}/json/list'
    with urllib.request.urlopen(url, timeout=3) as r:
        return json.loads(r.read().decode('utf-8'))


def find_codex_page(port=DEFAULT_PORT):
    targets = list_targets(port)
    for t in targets:
        if t.get('type') == 'page' and 'app://-' in (t.get('url') or ''):
            return t
    for t in targets:
        if t.get('type') == 'page' and t.get('webSocketDebuggerUrl'):
            return t
    return None


def _is_app_running():
    if sys.platform != 'darwin':
        return False
    r = subprocess.run(['pgrep', '-f', APP_BIN_MATCH], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=False)
    return r.returncode == 0


def restart_codex_app(with_cdp=True, port=DEFAULT_PORT):
    if sys.platform != 'darwin':
        sys.exit('当前 CDP 自动重启仅支持 macOS；其他平台请手动带 --remote-debugging-port 启动 Codex。')
    if not os.path.exists(APP_PATH):
        sys.exit(f'未找到 {APP_PATH}，请先安装官方 ChatGPT / Codex Desktop 应用。')
    subprocess.run(['osascript', '-e', f'tell application "{APP_PATH}" to quit'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=False)
    for _ in range(25):
        if not _is_app_running():
            break
        time.sleep(0.4)
    cmd = ['open', '-a', APP_PATH]
    if with_cdp:
        cmd += ['--args', f'--remote-debugging-port={port}', '--remote-debugging-address=127.0.0.1']
    subprocess.run(cmd, check=True)
    if not with_cdp:
        return None
    for _ in range(40):
        try:
            page = find_codex_page(port)
            if page:
                return page
        except Exception:
            pass
        time.sleep(0.5)
    sys.exit(f'已重启 {APP_PATH}，但在 127.0.0.1:{port} 未检测到 Codex 窗口，请确认应用已打开后重试。')


def apply_skin(theme_id, nick='涐', port=DEFAULT_PORT, restart=False, screenshot=None, force_mode=None):
    page = None
    if not restart:
        try:
            page = find_codex_page(port)
        except Exception:
            page = None
    if page is None:
        print(f'正在以本地回环 CDP（127.0.0.1:{port}）启动 {APP_PATH} …')
        page = restart_codex_app(with_cdp=True, port=port)

    bundle = build_bundle(theme_id, nick=nick, force_mode=force_mode)
    js = _build_inject_js(bundle)
    client = CDPClient(page['webSocketDebuggerUrl'])
    try:
        res = client.call('Runtime.evaluate', {'expression': js, 'returnByValue': True})
        if 'exceptionDetails' in res:
            raise RuntimeError(f'页面注入异常: {res["exceptionDetails"]}')
        val = (res.get('result') or {}).get('value') or {}
        if not val.get('ok') or not val.get('hasSkinClass'):
            raise RuntimeError(f'皮肤注入校验未通过: {val}')
        if screenshot:
            time.sleep(0.4)
            shot = client.call('Page.captureScreenshot', {'format': 'png'})
            os.makedirs(os.path.dirname(os.path.abspath(screenshot)), exist_ok=True)
            with open(screenshot, 'wb') as f:
                f.write(base64.b64decode(shot['data']))
        return val
    finally:
        client.close()


def restore_skin(port=DEFAULT_PORT, restart=False):
    removed = False
    try:
        page = find_codex_page(port)
        if page:
            client = CDPClient(page['webSocketDebuggerUrl'])
            try:
                client.call('Runtime.evaluate', {
                    'expression': 'if (window.__Y2K_CODEX_CLEANUP__) { window.__Y2K_CODEX_CLEANUP__(); true; } else { false; }',
                    'returnByValue': True,
                })
                removed = True
            finally:
                client.close()
    except Exception:
        pass
    if restart:
        restart_codex_app(with_cdp=False)
    return removed


def status_skin(port=DEFAULT_PORT):
    try:
        page = find_codex_page(port)
    except Exception:
        return {'cdpListening': False, 'active': False}
    if not page:
        return {'cdpListening': True, 'active': False}
    client = CDPClient(page['webSocketDebuggerUrl'])
    try:
        res = client.call('Runtime.evaluate', {
            'expression': '({ active: document.documentElement.classList.contains("y2k-codex-skin"), themeId: document.documentElement.getAttribute("data-y2k-theme"), mode: document.documentElement.getAttribute("data-y2k-mode") || document.documentElement.getAttribute("data-theme") })',
            'returnByValue': True,
        })
        val = (res.get('result') or {}).get('value') or {}
        val['cdpListening'] = True
        return val
    finally:
        client.close()


def main(argv=None):
    ap = argparse.ArgumentParser(description='Codex Desktop 回环 CDP 完整 QQ 皮肤注入器')
    ap.add_argument('--theme', default='qq2006-classic', choices=THEME_ORDER, help='皮肤主题 ID')
    ap.add_argument('--appearance', choices=('light', 'dark', 'system'), help='强制浅色或深色（默认跟随 Codex）')
    ap.add_argument('--me', default='涐', help='资料卡昵称')
    ap.add_argument('--port', type=int, default=DEFAULT_PORT, help='回环 CDP 端口（默认 9349）')
    ap.add_argument('--apply', action='store_true', help='注入完整 QQ 皮肤')
    ap.add_argument('--restart', action='store_true', help='重启 ChatGPT.app（--apply 时带 CDP，--restore 时不带 CDP）')
    ap.add_argument('--restore', action='store_true', help='还原 Codex Desktop 官方原版界面')
    ap.add_argument('--status', action='store_true', help='只读检查当前 CDP 与皮肤挂载状态')
    ap.add_argument('--screenshot', help='注入后截取真机 PNG 保存路径')
    a = ap.parse_args(argv)

    if a.status:
        print(json.dumps(status_skin(a.port), ensure_ascii=False, indent=2))
        return
    if a.restore:
        removed = restore_skin(a.port, restart=a.restart)
        if a.restart:
            print('已移除皮肤并干净重启 Codex Desktop（不带 CDP 调试端口）。')
        elif removed:
            print('已从当前 Codex Desktop 窗口移除 Y2K 皮肤，恢复官方原版界面。')
        else:
            print('当前未检测到活跃的 Y2K 皮肤。')
        return
    if a.apply:
        fm = a.appearance if a.appearance in ('light', 'dark') else None
        val = apply_skin(a.theme, nick=a.me, port=a.port, restart=a.restart, screenshot=a.screenshot, force_mode=fm)
        print(f'已为 Codex Desktop 注入「{THEME_META[a.theme]["label"]}」({a.theme}) 完整 QQ 皮肤：')
        print(f'  DOM 核验: skinClass={val["hasSkinClass"]} profile={val["hasProfile"]} infobar={val["hasInfoBar"]} switcher={val["hasSwitcher"]} rowAvatars={val["rowAvatars"]} mode={val["mode"]}')
        if a.screenshot:
            print(f'  真机截图: {a.screenshot}')
        return
    ap.print_help()


if __name__ == '__main__':
    main()
