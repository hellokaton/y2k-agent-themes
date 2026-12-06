#!/usr/bin/env python3
"""DeepSeek Harness (dsh) 官方 Cordis 完整 QQ 皮肤插件生成器与安装器。

核心边界：
- 生成标准的自包含 Cordis 插件包（`y2k-agent-themes-dsh`），通过官方 `dsh plugin --profile <name> add`
  安装到 `desktop`（/Applications/DeepSeek Harness.app）与/或 `web`（dsh web）profile。
- 绝不修改 DeepSeek Harness.app / app.asar / 代码签名，重启后持久生效，卸载即 100% 恢复原版。
- 零腾讯素材进仓库：头像、等级图标、VIP 与 QQ 宠物企鹅全部由本机下载校验（assets.lock.json）后打包为
  内联 Data URI，避免第三方插件 `/plugins/...` 静态路径 404 问题。
- 双通道生效：
  1) 通过官方 `ctx.theme.overrideTokens()` 注册 `{ light, dark }` 语义色板（--dsw-alias-* / --dsw-specific-*），
     无缝联动 DSH 原生浅色 / 深色 / 跟随系统；
  2) 通过作用域样式 `html.y2k-dsh-skin` + 轻量 DOM 增强实现完整 QQ 窗口标题栏、个人资料卡、好友分组、
     侧栏经典头像、顶部安全/音乐提示栏、QQ农场/宠物挂件、复古输入区、聊天泡泡与 9 套皮肤一键切换器。
"""
import argparse
import json
import os
import shutil
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import codex_cdp as CC

PKG_NAME = 'y2k-agent-themes-dsh'
PLUGIN_ID = 'y2k-agent-themes'
PLUGIN_VERSION = '0.2.0'

THEME_ORDER = CC.THEME_ORDER
THEME_META = CC.THEME_META


def _dsh_home():
    return os.environ.get('DSH_HOME', '').strip() or os.path.join(os.path.expanduser('~'), '.dsh')


def _default_plugin_dir():
    root = os.environ.get('Y2K_THEMES_CACHE_ROOT', '').strip() or os.path.join(
        os.environ.get('XDG_CACHE_HOME', '').strip() or os.path.join(os.path.expanduser('~'), '.cache'),
        'y2k-agent-themes',
    )
    return os.path.join(root, 'dsh-plugin')


def _build_dsw_tokens(v_light, v_dark):
    """Map our theme palette vars to DSH official --dsw-* {light, dark} token overrides."""
    def pair(kl, kd=None, fb_l='', fb_d=''):
        kd = kd or kl
        return {'light': v_light.get(kl, fb_l), 'dark': v_dark.get(kd, fb_d)}

    return {
        '--dsw-alias-bg-base': pair('paper'),
        '--dsw-alias-bg-layer-1': pair('side-bg'),
        '--dsw-alias-bg-layer-2': pair('strip-bg'),
        '--dsw-alias-bg-layer-3': pair('group-bg'),
        '--dsw-alias-bg-overlay': pair('menu-bg'),
        '--dsw-alias-bg-module-platform': pair('sel-bg'),
        '--dsw-alias-border-l1': pair('paper-border'),
        '--dsw-alias-border-l2': pair('side-border'),
        '--dsw-alias-border-l3': pair('group-border'),
        '--dsw-alias-border-l4': pair('input-border'),
        '--dsw-alias-border-selected': pair('sel-border'),
        '--dsw-alias-brand-primary': pair('acc'),
        '--dsw-alias-brand-text': pair('acc'),
        '--dsw-alias-label-primary': pair('text'),
        '--dsw-alias-label-primary-foreground': pair('text'),
        '--dsw-alias-label-secondary': pair('muted'),
        '--dsw-alias-label-tertiary': pair('muted'),
        '--dsw-alias-label-caption': pair('muted'),
        '--dsw-alias-label-dimmed': pair('muted'),
        '--dsw-alias-link': pair('acc'),
        '--dsw-alias-card-fill': pair('input-bg'),
        '--dsw-alias-card-fill-hover': pair('row-hover-bg'),
        '--dsw-alias-settings-card-fill': pair('side-bg'),
        '--dsw-alias-settings-card-stroke': pair('paper-border'),
        '--dsw-alias-interactive-bg-hover': pair('row-hover-bg'),
        '--dsw-alias-interactive-bg-active': pair('sel-bg'),
        '--dsw-alias-button-primary-fill': pair('btn-primary-bg'),
        '--dsw-alias-button-primary-hover': pair('acc'),
        '--dsw-alias-button-elevated-fill': pair('btn-bg'),
        '--dsw-alias-button-floating-fill': pair('btn-bg'),
        '--dsw-alias-button-floating-hover': pair('row-hover-bg'),
        '--dsw-alias-markdown-code-block': pair('code-bg'),
        '--dsw-alias-markdown-code-block-banner': pair('strip-bg'),
        '--dsw-alias-markdown-inline-code': pair('code-bg'),
        '--dsw-alias-scrollbar-bg-l1': pair('thumb'),
        '--dsw-alias-scrollbar-bg-l2': pair('thumb'),
        '--dsw-alias-scrollbar-hover-l1': pair('acc'),
        '--dsw-specific-sidebar-fill': pair('side-bg'),
        '--dsw-specific-sidebar-tint': pair('side-bg'),
        '--dsw-specific-sidebar-nav-item-active': pair('sel-bg'),
        '--dsw-specific-sidebar-nav-item-active-accent': pair('sel-border'),
        '--dsw-specific-input-major': pair('input-bg'),
        '--dsw-specific-bubble': pair('strip-bg'),
        '--dsw-specific-bubble-highlight': pair('sel-bg'),
        '--dsw-specific-menu': pair('menu-bg'),
        '--dsw-specific-selector': pair('btn-bg'),
    }


def build_bundle(active_theme='qq2006-classic', nick='涐', force_mode=None):
    base = CC.build_bundle(active_theme, nick=nick, force_mode=force_mode)
    for tid in THEME_ORDER:
        t = base['themes'][tid]
        t['dswTokens'] = _build_dsw_tokens(t['light'], t['dark'])
    base['buildId'] = int(time.time() * 1000)
    return base


DSH_SKIN_CSS = r"""
/* Y2K Agent Themes — DeepSeek Harness Full QQ Skin (100% scoped under html.y2k-dsh-skin) */
html.y2k-dsh-skin {
  --y2k-font: Tahoma, "PingFang SC", "Microsoft YaHei", sans-serif;
  --dsw-radius-xs: var(--q-radius);
  --dsw-radius-sm: var(--q-radius);
  --dsw-radius-md: var(--q-radius);
  --dsw-radius-lg: var(--q-radius);
  --dsw-radius-xl: var(--q-radius);
  --dsw-radius-panel: var(--q-radius);
  --dsw-menu-backdrop-filter: none;
}

html.y2k-dsh-skin body {
  font-family: var(--y2k-font) !important;
  background: var(--q-frame) !important;
  color: var(--q-text) !important;
}

/* 1. 主窗口整体与侧栏（只作用于顶层外壳 frame，绝不误伤会话内 tnXGgG_frame） */
html.y2k-dsh-skin [class*="_frame"]:has(> [class*="_sidebarCol"]) {
  background: var(--q-frame) !important;
}
html.y2k-dsh-skin [data-conversation-scroll] [class*="_frame"] {
  background: transparent !important;
}

html.y2k-dsh-skin [class*="_sidebarCol"] {
  background: var(--q-side-bg) !important;
  border-right: 1px solid var(--q-side-border) !important;
  box-shadow: inset -1px 0 0 rgba(255, 255, 255, .14) !important;
}

html.y2k-dsh-skin [class*="_sidebarCol"] [class*="_root"]:not([class*="_collapsed"]) {
  background: var(--q-side-bg) !important;
  padding-top: 0 !important;
}
html.y2k-dsh-skin [class*="_sidebarCol"] [class*="_root"][class*="_collapsed"] {
  background: var(--q-side-bg) !important;
}

/* Web / 非 darwin：展开态侧栏 _logoRow 与右侧 header 0px 对齐，贯通 42px QQ 光泽标题栏 */
html.y2k-dsh-skin:not([data-platform="darwin"]) [class*="_sidebarCol"] [class*="_root"]:not([class*="_collapsed"]) [class*="_logoRow"] {
  background: var(--q-title-bg) !important;
  border-bottom: 2px solid var(--q-title-border) !important;
  box-shadow: var(--q-title-hi) !important;
  color: var(--q-title-fg) !important;
  box-sizing: border-box !important;
  min-height: 42px !important;
  height: 42px !important;
  padding: 0 10px 0 14px !important;
  margin: 0 -8px 4px -8px !important;
  width: calc(100% + 16px) !important;
  max-width: none !important;
  border-radius: 0 !important;
  display: flex !important;
  align-items: center !important;
}

/* macOS Desktop（data-platform="darwin"）：_topStrip 承接红黄绿交通灯并成为 42px QQ 光泽标题栏，
   与右侧 header 0px 齐平；其下 _logoRow 恢复简洁侧栏品牌行，绝不重叠交通灯也不出现双标题栏 */
html.y2k-dsh-skin[data-platform="darwin"] [class*="_sidebarCol"] [class*="_root"]:not([class*="_collapsed"]) [class*="_topStrip"] {
  background: var(--q-title-bg) !important;
  border-bottom: 2px solid var(--q-title-border) !important;
  box-shadow: var(--q-title-hi) !important;
  color: var(--q-title-fg) !important;
  box-sizing: border-box !important;
  min-height: 42px !important;
  height: 42px !important;
  margin: 0 -8px 0 -8px !important;
  padding: 0 10px 0 78px !important;
  width: calc(100% + 16px) !important;
  border-radius: 0 !important;
  display: flex !important;
  align-items: center !important;
  justify-content: flex-end !important;
}
html.y2k-dsh-skin[data-platform="darwin"] [class*="_sidebarCol"] [class*="_root"]:not([class*="_collapsed"]) [class*="_topStrip"] button,
html.y2k-dsh-skin[data-platform="darwin"] [class*="_sidebarCol"] [class*="_root"]:not([class*="_collapsed"]) [class*="_topStrip"] svg {
  color: var(--q-title-fg) !important;
}
html.y2k-dsh-skin[data-platform="darwin"] [class*="_sidebarCol"] [class*="_root"]:not([class*="_collapsed"]) [class*="_logoRow"] {
  background: transparent !important;
  border: none !important;
  box-shadow: none !important;
  height: 30px !important;
  min-height: 30px !important;
  margin: 4px 0 0 0 !important;
  padding: 0 2px !important;
  width: 100% !important;
}
html.y2k-dsh-skin[data-platform="darwin"] [class*="_sidebarCol"] [class*="_root"]:not([class*="_collapsed"]) [class*="_brandIdentity"],
html.y2k-dsh-skin[data-platform="darwin"] [class*="_sidebarCol"] [class*="_root"]:not([class*="_collapsed"]) [class*="_brandIdentity"] svg {
  color: var(--q-text) !important;
}

/* 侧栏折叠态：隐藏资料卡/挂件，保持图标栏整洁对齐 */
html.y2k-dsh-skin [data-sidebar-collapsed="true"] #y2k-dsh-profile,
html.y2k-dsh-skin [data-sidebar-collapsed="true"] #y2k-dsh-widget,
html.y2k-dsh-skin [class*="_collapsed"] #y2k-dsh-profile,
html.y2k-dsh-skin [class*="_collapsed"] #y2k-dsh-widget {
  display: none !important;
}
html.y2k-dsh-skin [class*="_collapsed"] [class*="_logoRow"] {
  background: transparent !important;
  border: none !important;
  box-shadow: none !important;
  width: auto !important;
  margin: 0 0 10px 0 !important;
  padding: 0 !important;
}
html.y2k-dsh-skin [class*="_collapsed"] [class*="_iconButton"] {
  color: var(--q-icon) !important;
  border-radius: var(--q-radius) !important;
}
html.y2k-dsh-skin [class*="_collapsed"] [class*="_iconButton"]:hover {
  background: var(--q-row-hover-bg) !important;
}
/* macOS 折叠态顶部悬浮的展开按钮与新会话按钮落在光泽标题栏上，统一取 --q-title-fg */
html.y2k-dsh-skin [data-shell-leading] button,
html.y2k-dsh-skin [data-shell-leading] svg {
  color: var(--q-title-fg) !important;
}

html.y2k-dsh-skin:not([data-platform="darwin"]) [class*="_sidebarCol"] [class*="_brand"] {
  margin-top: 0 !important;
  margin-bottom: 0 !important;
  color: var(--q-title-fg) !important;
}
html.y2k-dsh-skin:not([data-platform="darwin"]) [class*="_sidebarCol"] [class*="_root"]:not([class*="_collapsed"]) [class*="_logoRow"] > button,
html.y2k-dsh-skin:not([data-platform="darwin"]) [class*="_sidebarCol"] [class*="_root"]:not([class*="_collapsed"]) [class*="_logoRow"] > button svg {
  color: var(--q-title-fg) !important;
}
/* Web 标题栏上的品牌 logo & HARNESS 徽章在任意浅/深标题栏均保持高对比度 */
html.y2k-dsh-skin:not([data-platform="darwin"]) [class*="_sidebarCol"] [class*="_root"]:not([class*="_collapsed"]) [class*="_logoRow"] {
  --dsw-alias-label-primary: var(--q-title-fg);
  --dsw-alias-label-primary-foreground: var(--q-title-fg);
}
html.y2k-dsh-skin:not([data-platform="darwin"])[data-y2k-title-light="1"] [class*="_sidebarCol"] [class*="_root"]:not([class*="_collapsed"]) [class*="_logoRow"] {
  --dsw-alias-bg-base: var(--q-title-border);
  --dsw-alias-label-primary-inverted: var(--q-title-border);
  --dsw-alias-label-on-color: var(--q-title-border);
}
html.y2k-dsh-skin:not([data-platform="darwin"])[data-y2k-title-light="0"] [class*="_sidebarCol"] [class*="_root"]:not([class*="_collapsed"]) [class*="_logoRow"] {
  --dsw-alias-bg-base: #ffffff;
  --dsw-alias-label-primary-inverted: #ffffff;
  --dsw-alias-label-on-color: #ffffff;
}
html.y2k-dsh-skin:not([data-platform="darwin"]) [class*="_sidebarCol"] [class*="_root"]:not([class*="_collapsed"]) [class*="_brandIdentity"],
html.y2k-dsh-skin:not([data-platform="darwin"]) [class*="_sidebarCol"] [class*="_root"]:not([class*="_collapsed"]) [class*="_brandIdentity"] svg {
  color: var(--q-title-fg) !important;
  filter: none !important;
}

/* 2. 经典 QQ 个人资料卡（与新会话按钮、工作区分组条严格 0px 左右齐平） */
#y2k-dsh-profile {
  margin: 6px 0 6px 0 !important;
  padding: 8px 9px !important;
  border-radius: var(--q-radius) !important;
  background: var(--q-strip-bg) !important;
  border: 1px solid var(--q-strip-border) !important;
  box-shadow: inset 0 1px 0 rgba(255, 255, 255, .28), 0 1px 3px rgba(0, 0, 0, .14) !important;
  display: flex !important;
  align-items: center !important;
  gap: 9px !important;
  flex-shrink: 0 !important;
  font-family: var(--y2k-font) !important;
  box-sizing: border-box !important;
  width: 100% !important;
}
#y2k-dsh-profile .y2k-av-wrap {
  position: relative;
  width: 42px;
  height: 42px;
  flex-shrink: 0;
  border-radius: 3px;
  border: 2px solid var(--q-avatar-ring);
  background: var(--q-paper);
  box-shadow: 0 1px 3px rgba(0, 0, 0, .28);
  overflow: visible;
}
#y2k-dsh-profile .y2k-av {
  width: 100%;
  height: 100%;
  object-fit: cover;
  border-radius: 1px;
  display: block;
}
#y2k-dsh-profile .y2k-online {
  position: absolute;
  right: -3px;
  bottom: -3px;
  width: 12px;
  height: 12px;
  image-rendering: pixelated;
}
#y2k-dsh-profile .y2k-meta {
  min-width: 0;
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 2px;
}
#y2k-dsh-profile .y2k-nick-row {
  display: flex;
  align-items: center;
  gap: 4px;
  min-width: 0;
}
#y2k-dsh-profile .y2k-nick {
  font-size: 13px;
  font-weight: 700;
  color: var(--q-strip-fg);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}
#y2k-dsh-profile .y2k-levels {
  display: flex;
  align-items: center;
  gap: 2px;
  margin-top: 1px;
}
#y2k-dsh-profile .y2k-levels img {
  height: 12px;
  width: auto;
  image-rendering: pixelated;
}
#y2k-dsh-profile .y2k-sign {
  font-size: 11px;
  color: var(--q-muted);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
  margin-top: 1px;
}

/* 3. 新会话按钮 & 侧栏全局导航项（与资料卡/分组条 0px 齐平） */
html.y2k-dsh-skin [class*="_sidebarCol"] [class*="_root"]:not([class*="_collapsed"]) [class*="_newSessionRow"] {
  margin: 2px 0 6px 0 !important;
}
html.y2k-dsh-skin [class*="_sidebarCol"] [class*="_root"]:not([class*="_collapsed"]) [class*="_newSessionRow"] button,
html.y2k-dsh-skin [class*="_sidebarCol"] [class*="_root"]:not([class*="_collapsed"]) button[class*="_newSession"] {
  background: var(--q-btn-bg) !important;
  border: 1px solid var(--q-btn-border) !important;
  border-radius: var(--q-radius) !important;
  color: var(--q-btn-fg) !important;
  box-shadow: inset 0 1px 0 rgba(255, 255, 255, .32), 0 1px 2px rgba(0, 0, 0, .12) !important;
  font-weight: 600 !important;
}
html.y2k-dsh-skin [class*="_sidebarCol"] [class*="_root"]:not([class*="_collapsed"]) [class*="_newSessionRow"] button:hover,
html.y2k-dsh-skin [class*="_sidebarCol"] [class*="_root"]:not([class*="_collapsed"]) button[class*="_newSession"]:hover {
  background: var(--q-row-hover-bg) !important;
  border-color: var(--q-row-hover-border) !important;
}
html.y2k-dsh-skin [class*="_panelRow"] {
  border-radius: var(--q-radius) !important;
  border: 1px solid transparent !important;
  color: var(--q-text) !important;
}
html.y2k-dsh-skin [class*="_panelRow"]:hover {
  background: var(--q-row-hover-bg) !important;
  border-color: var(--q-row-hover-border) !important;
}
html.y2k-dsh-skin [class*="_panelEntryActive"] [class*="_panelRow"] {
  background: var(--q-sel-bg) !important;
  border-color: var(--q-sel-border) !important;
  color: var(--q-sel-fg) !important;
}
html.y2k-dsh-skin [class*="_panelGlyph"] svg {
  color: var(--q-icon) !important;
}

/* 4. 侧栏好友分组（工作区）与好友会话行 */
html.y2k-dsh-skin [data-sidebar-workspace-header] {
  border-top: 1px solid var(--q-paper-border) !important;
  margin-top: 4px !important;
  padding-top: 4px !important;
}
html.y2k-dsh-skin [data-sidebar-workspace-header] span {
  color: var(--q-muted) !important;
  font-weight: 700 !important;
  font-size: 12px !important;
}
html.y2k-dsh-skin [data-sidebar-workspace-header] button svg {
  color: var(--q-icon) !important;
}

/* 工作区分组条 = QQ 好友分组栏 */
html.y2k-dsh-skin [role="treeitem"][data-row-key^="workspace:"],
html.y2k-dsh-skin [role="treeitem"][data-row-key="ungrouped"],
html.y2k-dsh-skin [role="treeitem"][class*="projectRow"] {
  background: var(--q-group-bg) !important;
  border: 1px solid var(--q-group-border) !important;
  border-radius: var(--q-radius) !important;
  color: var(--q-group-fg) !important;
  font-weight: 700 !important;
  margin-top: 4px !important;
  margin-bottom: 3px !important;
  box-shadow: inset 0 1px 0 rgba(255, 255, 255, .24) !important;
}
html.y2k-dsh-skin [role="treeitem"][data-row-key^="workspace:"] svg,
html.y2k-dsh-skin [role="treeitem"][data-row-key="ungrouped"] svg,
html.y2k-dsh-skin [role="treeitem"][class*="projectRow"] svg {
  color: var(--q-icon) !important;
}
html.y2k-dsh-skin [role="treeitem"][data-y2k-prefix]::before {
  content: attr(data-y2k-prefix);
  color: var(--q-group-fg);
  font-size: 12px;
  line-height: 1;
  font-weight: 700;
  margin-right: 4px;
  flex-shrink: 0;
  opacity: 1;
}

/* 会话行 = QQ 好友列表项（挂 18×18 经典 QQ2008 头像） */
html.y2k-dsh-skin [role="treeitem"][data-row-key^="session:"],
html.y2k-dsh-skin [role="treeitem"][class*="sessionRow"] {
  border-radius: var(--q-radius) !important;
  border: 1px solid transparent !important;
  color: var(--q-text) !important;
  margin-bottom: 1px !important;
  transition: background .1s ease, border-color .1s ease;
}
html.y2k-dsh-skin [role="treeitem"][data-row-key^="session:"]:hover,
html.y2k-dsh-skin [role="treeitem"][class*="sessionRow"]:hover {
  background: var(--q-row-hover-bg) !important;
  border-color: var(--q-row-hover-border) !important;
}
html.y2k-dsh-skin [role="treeitem"][data-row-key^="session:"][aria-selected="true"],
html.y2k-dsh-skin [role="treeitem"][class*="sessionRow"][aria-selected="true"],
html.y2k-dsh-skin [role="treeitem"][class*="sessionRow"][class*="selected"] {
  background: var(--q-sel-bg) !important;
  border-color: var(--q-sel-border) !important;
  color: var(--q-sel-fg) !important;
  font-weight: 700 !important;
  box-shadow: inset 0 1px 0 rgba(255, 255, 255, .28) !important;
}
html.y2k-dsh-skin [role="treeitem"][data-row-key^="session:"][aria-selected="true"] *,
html.y2k-dsh-skin [role="treeitem"][class*="sessionRow"][aria-selected="true"] * {
  color: var(--q-sel-fg) !important;
}

.y2k-dsh-row-av {
  width: 18px !important;
  height: 18px !important;
  min-width: 18px !important;
  border-radius: 2px !important;
  border: 1px solid var(--q-avatar-ring) !important;
  object-fit: cover !important;
  image-rendering: pixelated !important;
  margin-right: 6px !important;
  flex-shrink: 0 !important;
  pointer-events: none !important;
  background: var(--q-paper) !important;
}

/* 侧栏底部 QQ农场 / QQ宠物 挂件（与资料卡/分组条 0px 齐平） */
#y2k-dsh-widget {
  margin: 4px 0 6px 0 !important;
  padding: 7px 9px !important;
  border-radius: var(--q-radius) !important;
  background: var(--q-strip-bg) !important;
  border: 1px solid var(--q-strip-border) !important;
  color: var(--q-strip-fg) !important;
  font-family: var(--y2k-font) !important;
  font-size: 11px !important;
  display: flex !important;
  align-items: center !important;
  gap: 8px !important;
  flex-shrink: 0 !important;
  box-sizing: border-box !important;
  width: 100% !important;
}
#y2k-dsh-widget img {
  width: 28px;
  height: 28px;
  image-rendering: pixelated;
  flex-shrink: 0;
}
#y2k-dsh-widget .y2k-w-body {
  min-width: 0;
  flex: 1;
}
#y2k-dsh-widget .y2k-w-title {
  font-weight: 700;
  font-size: 11.5px;
  color: var(--q-strip-fg);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}
#y2k-dsh-widget .y2k-w-sub {
  font-size: 10.5px;
  color: var(--q-muted);
  margin-top: 2px;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}
#y2k-dsh-widget .y2k-w-bar {
  height: 5px;
  margin-top: 4px;
  border-radius: 2px;
  background: rgba(0, 0, 0, .14);
  overflow: hidden;
  border: 1px solid var(--q-paper-border);
}
#y2k-dsh-widget .y2k-w-fill {
  height: 100%;
  width: 78%;
  background: var(--q-acc);
}

/* 侧栏底栏 */
html.y2k-dsh-skin [class*="_footArea"] {
  border-top: 1px solid var(--q-paper-border) !important;
  background: var(--q-side-bg) !important;
}
html.y2k-dsh-skin [class*="_footArea"] button {
  border-radius: var(--q-radius) !important;
  color: var(--q-text) !important;
}
html.y2k-dsh-skin [class*="_footArea"] button:hover {
  background: var(--q-row-hover-bg) !important;
}

/* 5. 右侧主工作区 + 顶部 40px 光泽标题栏 */
html.y2k-dsh-skin [class*="_centerCol"],
html.y2k-dsh-skin [class*="_mainPanel"],
html.y2k-dsh-skin [data-conversation-region],
html.y2k-dsh-skin [data-conversation-scroll] {
  background-color: var(--q-paper) !important;
  background-image: var(--q-paper-deco) !important;
  background-size: var(--q-paper-deco-size) !important;
  color: var(--q-text) !important;
}

/* Home 空白 header：42px 完整光泽 QQ 标题栏（与左侧品牌条 0px 齐平） */
html.y2k-dsh-skin header[class*="_header"][class*="headerBlank"] {
  background: var(--q-title-bg) !important;
  border-bottom: 2px solid var(--q-title-border) !important;
  box-shadow: var(--q-title-hi), 0 2px 6px rgba(0, 0, 0, .18) !important;
  color: var(--q-title-fg) !important;
  box-sizing: border-box !important;
  min-height: 42px !important;
  height: 42px !important;
  position: relative !important;
}
html.y2k-dsh-skin header[class*="_header"][class*="headerBlank"] button,
html.y2k-dsh-skin header[class*="_header"][class*="headerBlank"] svg {
  color: var(--q-title-fg) !important;
}

/* 会话页 header（顶行 42px 光泽标题栏 + 次行对话/轨迹复古标签条） */
html.y2k-dsh-skin header[class*="_header"]:not([class*="headerBlank"]) {
  background: var(--q-strip-bg) !important;
  border-bottom: 1px solid var(--q-strip-border) !important;
  padding: 0 !important;
  box-sizing: border-box !important;
}
html.y2k-dsh-skin header[class*="_header"]:not([class*="headerBlank"]) [class*="_headerLeading"] {
  background: var(--q-title-bg) !important;
  border-bottom: 2px solid var(--q-title-border) !important;
  box-shadow: var(--q-title-hi) !important;
  color: var(--q-title-fg) !important;
  box-sizing: border-box !important;
  min-height: 42px !important;
  height: 42px !important;
  padding: 0 6px !important;
  margin: 0 !important;
}
html.y2k-dsh-skin header[class*="_header"]:not([class*="headerBlank"]) [class*="_headerLeading"]:empty {
  padding: 0 !important;
}
html.y2k-dsh-skin header[class*="_header"]:not([class*="headerBlank"]) [class*="_titleRow"] {
  background: var(--q-title-bg) !important;
  border-bottom: 2px solid var(--q-title-border) !important;
  box-shadow: var(--q-title-hi) !important;
  color: var(--q-title-fg) !important;
  box-sizing: border-box !important;
  width: 100% !important;
  min-height: 42px !important;
  height: 42px !important;
  padding: 0 18px 0 16px !important;
  margin: 0 !important;
}
html.y2k-dsh-skin header[class*="_header"]:not([class*="headerBlank"]) [data-conversation-header-corner] {
  margin-right: 0 !important;
  right: 12px !important;
}
/* 右侧边栏（文件 / 终端 / 预览）统一复古边框与底色 */
html.y2k-dsh-skin [data-rightbar-col] {
  background: var(--q-side-bg) !important;
  border-left: 1px solid var(--q-side-border) !important;
}
html.y2k-dsh-skin [data-rightbar-col][data-rightbar-collapsed="true"] {
  border-left: none !important;
}
html.y2k-dsh-skin header[class*="_header"]:not([class*="headerBlank"]) [class*="_titleRow"] *,
html.y2k-dsh-skin header[class*="_header"]:not([class*="headerBlank"]) [class*="_titleRow"] svg {
  color: var(--q-title-fg) !important;
}
html.y2k-dsh-skin header[class*="_header"]:not([class*="headerBlank"]) [class*="_titleRow"] [class*="_crumb"],
html.y2k-dsh-skin header[class*="_header"]:not([class*="headerBlank"]) [class*="_titleRow"] [class*="_crumbCurrent"] {
  text-shadow: var(--q-title-shadow) !important;
  font-weight: 700 !important;
}
html.y2k-dsh-skin header[class*="_header"]:not([class*="headerBlank"]) [class*="_viewTabs"],
html.y2k-dsh-skin header[class*="_header"]:not([class*="headerBlank"]) [class*="_tabs"] {
  background: var(--q-strip-bg) !important;
  padding-left: 14px !important;
}
html.y2k-dsh-skin header[class*="_header"]:not([class*="headerBlank"]) [class*="_tab"] {
  color: var(--q-strip-fg) !important;
  border-radius: var(--q-radius) !important;
}
html.y2k-dsh-skin header[class*="_header"]:not([class*="headerBlank"]) [class*="_tabActive"] {
  color: var(--q-acc) !important;
  font-weight: 700 !important;
}

/* Home 标题栏居中复古标题（对称留白 210px，绝不与右上角换肤胶囊碰撞） */
#y2k-dsh-title {
  position: absolute;
  inset: 0 210px 0 210px;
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
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
  z-index: 2;
}
#y2k-dsh-title img {
  width: 17px;
  height: 17px;
  image-rendering: pixelated;
  flex-shrink: 0;
}

/* 6. 非重叠顶部 QQ 安全提示 / QQ 空间音乐条（正常 flex 流，不遮挡 hero 或消息） */
#y2k-dsh-infobar {
  flex-shrink: 0 !important;
  display: flex !important;
  align-items: center !important;
  gap: 8px !important;
  padding: 5px 14px !important;
  background: var(--q-infobar-bg) !important;
  border-bottom: 1px solid var(--q-infobar-border) !important;
  color: var(--q-infobar-fg) !important;
  font-family: var(--y2k-font) !important;
  font-size: 12px !important;
  line-height: 1.4 !important;
  user-select: none !important;
}
#y2k-dsh-infobar .y2k-ib-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: var(--q-acc);
  border: 1px solid var(--q-infobar-border);
  flex-shrink: 0;
}
#y2k-dsh-infobar .y2k-ib-text {
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

/* 7. Hero 欢迎区与复古 QQ 输入框 */
html.y2k-dsh-skin [class*="_headline"] {
  color: var(--q-text) !important;
  font-family: var(--y2k-font) !important;
}
html.y2k-dsh-skin [class*="_previewBadge"] {
  background: var(--q-strip-bg) !important;
  border: 1px solid var(--q-strip-border) !important;
  color: var(--q-strip-fg) !important;
  border-radius: var(--q-radius) !important;
}
html.y2k-dsh-skin [class*="_heroWorkspaceRow"] button {
  background: var(--q-btn-bg) !important;
  border: 1px solid var(--q-btn-border) !important;
  border-radius: var(--q-radius) !important;
  color: var(--q-btn-fg) !important;
  box-shadow: inset 0 1px 0 rgba(255, 255, 255, .28) !important;
}
html.y2k-dsh-skin [class*="_heroWorkspaceRow"] button:hover {
  background: var(--q-row-hover-bg) !important;
  border-color: var(--q-row-hover-border) !important;
}
html.y2k-dsh-skin [class*="_heroWorkspaceRow"] button svg {
  color: var(--q-icon) !important;
}

/* 输入框整体：复古硬边 + 经典 QQ 底部工具条（0 像素错位） */
html.y2k-dsh-skin [data-composer-card="true"] {
  background: var(--q-input-bg) !important;
  border: 1px solid var(--q-input-border) !important;
  border-radius: var(--q-radius) !important;
  box-shadow: inset 0 1px 2px rgba(0, 0, 0, .08), 0 2px 6px rgba(0, 0, 0, .1) !important;
  overflow: hidden !important;
  padding: 0 !important;
}
html.y2k-dsh-skin [data-composer-card="true"]:focus-within {
  border-color: var(--q-acc) !important;
  box-shadow: 0 0 0 1px var(--q-acc), 0 2px 8px rgba(0, 0, 0, .14) !important;
}
html.y2k-dsh-skin [data-composer-card="true"] [data-input-scroll="true"] {
  background: var(--q-input-bg) !important;
  padding: 8px 10px 6px !important;
}
html.y2k-dsh-skin [data-composer-input="true"] {
  color: var(--q-text) !important;
  font-family: var(--y2k-font) !important;
}
html.y2k-dsh-skin [data-composer-placeholder="true"] {
  color: var(--q-muted) !important;
}
html.y2k-dsh-skin [data-composer-card="true"] > [class*="_row"] {
  background: var(--q-strip-bg) !important;
  border-top: 1px solid var(--q-strip-border) !important;
  padding: 6px 10px !important;
  margin: 0 !important;
  border-radius: 0 !important;
}
html.y2k-dsh-skin [data-composer-card="true"] button[class*="_add"],
html.y2k-dsh-skin [data-composer-card="true"] [class*="_modes"] button,
html.y2k-dsh-skin [data-composer-card="true"] [class*="_standardControls"] button {
  background: var(--q-btn-bg) !important;
  border: 1px solid var(--q-btn-border) !important;
  border-radius: var(--q-radius) !important;
  color: var(--q-btn-fg) !important;
  box-shadow: inset 0 1px 0 rgba(255, 255, 255, .28) !important;
}
html.y2k-dsh-skin [data-composer-card="true"] button[class*="_add"]:hover,
html.y2k-dsh-skin [data-composer-card="true"] [class*="_modes"] button:hover,
html.y2k-dsh-skin [data-composer-card="true"] [class*="_standardControls"] button:hover {
  background: var(--q-row-hover-bg) !important;
  border-color: var(--q-row-hover-border) !important;
}
html.y2k-dsh-skin [data-composer-card="true"] button[class*="_primary"] {
  background: var(--q-btn-primary-bg) !important;
  border: 1px solid var(--q-btn-primary-border) !important;
  border-radius: var(--q-radius) !important;
  color: var(--q-btn-primary-fg) !important;
  box-shadow: inset 0 1px 0 rgba(255, 255, 255, .36) !important;
}
html.y2k-dsh-skin [data-composer-card="true"] button[class*="_primary"]:disabled {
  background: var(--q-btn-bg) !important;
  border-color: var(--q-btn-border) !important;
  color: var(--q-muted) !important;
  opacity: .72 !important;
  box-shadow: inset 0 1px 0 rgba(255, 255, 255, .22) !important;
}
html.y2k-dsh-skin [data-composer-card="true"] button[class*="_primary"]:not(:disabled) svg {
  color: var(--q-btn-primary-fg) !important;
}
html.y2k-dsh-skin [data-composer-card="true"] button[class*="_primary"]:disabled svg {
  color: var(--q-muted) !important;
}

/* 8. 聊天消息泡泡、弹出菜单/弹窗、代码块与滚动条（禁止现代毛玻璃，一律硬朗复古边框） */
html.y2k-dsh-skin [role="menu"],
html.y2k-dsh-skin [role="listbox"],
html.y2k-dsh-skin [role="dialog"] {
  background: var(--q-menu-bg) !important;
  border: 1px solid var(--q-menu-border) !important;
  border-radius: var(--q-radius) !important;
  backdrop-filter: none !important;
  -webkit-backdrop-filter: none !important;
  box-shadow: 0 6px 22px rgba(0, 0, 0, .28) !important;
}
html.y2k-dsh-skin [data-message-bubble] {
  background: var(--q-strip-bg) !important;
  border: 1px solid var(--q-strip-border) !important;
  border-radius: var(--q-radius) !important;
  color: var(--q-text) !important;
  box-shadow: 0 1px 2px rgba(0, 0, 0, .08) !important;
}
html.y2k-dsh-skin pre,
html.y2k-dsh-skin code {
  border-color: var(--q-code-border) !important;
}
html.y2k-dsh-skin pre {
  background: var(--q-code-bg) !important;
  border: 1px solid var(--q-code-border) !important;
  border-radius: var(--q-radius) !important;
}
html.y2k-dsh-skin ::-webkit-scrollbar-thumb {
  background: var(--q-thumb) !important;
  border-radius: 2px !important;
}
html.y2k-dsh-skin ::-webkit-scrollbar-track {
  background: var(--q-track) !important;
}

/* 9. 右上角快速换肤按钮与 9 套主题面板（z-index 高于页面内容，低于弹窗） */
#y2k-dsh-switcher {
  position: fixed;
  top: 7px;
  right: 52px;
  z-index: 60;
  font-family: var(--y2k-font, Tahoma, "PingFang SC", sans-serif);
}
#y2k-dsh-sw-btn {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  height: 26px;
  padding: 0 9px;
  border-radius: var(--q-radius, 3px);
  border: 1px solid var(--q-btn-border, #5a8cc8);
  background: var(--q-btn-bg, #eaf5ff);
  color: var(--q-btn-fg, #142846);
  font-size: 12px;
  font-weight: 700;
  cursor: pointer;
  box-shadow: inset 0 1px 0 rgba(255, 255, 255, .36), 0 1px 3px rgba(0, 0, 0, .2);
  white-space: nowrap;
}
#y2k-dsh-sw-btn:hover {
  filter: brightness(1.05);
}
#y2k-dsh-switcher .y2k-dot {
  width: 9px;
  height: 9px;
  border-radius: 50%;
  border: 1px solid rgba(0, 0, 0, .28);
  flex-shrink: 0;
  display: inline-block;
}
#y2k-dsh-sw-panel {
  display: none;
  position: absolute;
  top: 32px;
  right: 0;
  width: 244px;
  padding: 8px;
  border-radius: var(--q-radius, 3px);
  background: var(--q-menu-bg, #ffffff);
  border: 1px solid var(--q-menu-border, #0a56b8);
  color: var(--q-text, #1a2a3a);
  box-shadow: 0 8px 24px rgba(0, 0, 0, .28);
}
#y2k-dsh-sw-panel.open {
  display: block;
}
#y2k-dsh-sw-panel .y2k-sw-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 2px 4px 6px;
  margin-bottom: 6px;
  border-bottom: 1px solid var(--q-paper-border, #c5dcf5);
  font-size: 12px;
  font-weight: 700;
}
#y2k-dsh-sw-panel .y2k-sw-mode {
  display: flex;
  gap: 4px;
}
#y2k-dsh-sw-panel .y2k-sw-mode button {
  padding: 2px 7px;
  font-size: 11px;
  border-radius: 2px;
  border: 1px solid var(--q-btn-border, #7fa6d4);
  background: var(--q-btn-bg, #eaf5ff);
  color: var(--q-btn-fg, #142846);
  cursor: pointer;
}
#y2k-dsh-sw-panel .y2k-sw-mode button.active {
  background: var(--q-btn-primary-bg, #2a78d0);
  border-color: var(--q-btn-primary-border, #1d5da3);
  color: var(--q-btn-primary-fg, #ffffff);
  font-weight: 700;
}
#y2k-dsh-sw-panel .y2k-sw-list {
  display: flex;
  flex-direction: column;
  gap: 3px;
}
#y2k-dsh-sw-panel .y2k-sw-item {
  display: flex;
  align-items: center;
  gap: 8px;
  width: 100%;
  padding: 5px 7px;
  border-radius: 2px;
  border: 1px solid transparent;
  background: transparent;
  color: var(--q-text, #1a2a3a);
  font-size: 12px;
  text-align: left;
  cursor: pointer;
}
#y2k-dsh-sw-panel .y2k-sw-item:hover {
  background: var(--q-row-hover-bg, #d9ecff);
  border-color: var(--q-row-hover-border, #7fb2ea);
}
#y2k-dsh-sw-panel .y2k-sw-item.active {
  background: var(--q-sel-bg, #ffeaa8);
  border-color: var(--q-sel-border, #e59a1a);
  color: var(--q-sel-fg, #3a2600);
  font-weight: 700;
}
#y2k-dsh-sw-panel .y2k-sw-era {
  margin-left: auto;
  font-size: 10.5px;
  opacity: .72;
}
#y2k-dsh-sw-panel .y2k-sw-foot {
  margin-top: 6px;
  padding-top: 6px;
  border-top: 1px solid var(--q-paper-border, #c5dcf5);
  display: flex;
  justify-content: flex-end;
}
#y2k-dsh-sw-panel .y2k-sw-restore {
  width: 100%;
  padding: 5px 8px;
  font-size: 11.5px;
  border-radius: 2px;
  border: 1px solid var(--q-btn-border, #7fa6d4);
  background: var(--q-btn-bg, #eaf5ff);
  color: var(--q-btn-fg, #142846);
  cursor: pointer;
}
#y2k-dsh-sw-panel .y2k-sw-restore:hover {
  background: var(--q-row-hover-bg, #d9ecff);
}

/* 10. 设置 → 通用 中的 Y2K 怀旧皮肤选择器（无论皮肤开/关都可读） */
.y2k-set-wrap {
  border-bottom: 0.5px solid var(--dsw-alias-border-l2, #d8dde6);
  padding: 16px 0;
  display: flex;
  flex-direction: column;
  gap: 10px;
}
.y2k-set-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
}
.y2k-set-title {
  font-size: 14px;
  font-weight: 600;
  color: var(--dsw-alias-label-primary, #1f2328);
}
.y2k-set-sub {
  font-size: 12px;
  color: var(--dsw-alias-label-secondary, #656d76);
  margin-top: 2px;
}
.y2k-set-grid {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 8px;
}
.y2k-set-card {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 8px 10px;
  border-radius: 6px;
  border: 1px solid var(--dsw-alias-border-l2, #d0d7de);
  background: var(--dsw-alias-bg-layer-1, #f6f8fa);
  color: var(--dsw-alias-label-primary, #1f2328);
  cursor: pointer;
  text-align: left;
  font-size: 12.5px;
}
.y2k-set-card:hover {
  border-color: var(--dsw-alias-brand-primary, #2182da);
}
.y2k-set-card[data-active="true"] {
  border-color: var(--dsw-alias-brand-primary, #2182da);
  box-shadow: 0 0 0 1px var(--dsw-alias-brand-primary, #2182da);
  font-weight: 700;
}
.y2k-set-swatch {
  width: 12px;
  height: 12px;
  border-radius: 50%;
  flex-shrink: 0;
  border: 1px solid rgba(0, 0, 0, .2);
}
.y2k-set-nick-row {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 12.5px;
  color: var(--dsw-alias-label-secondary, #656d76);
}
.y2k-set-nick-input {
  width: 180px;
  padding: 4px 8px;
  border-radius: 4px;
  border: 1px solid var(--dsw-alias-border-l2, #d0d7de);
  background: var(--dsw-alias-bg-base, #ffffff);
  color: var(--dsw-alias-label-primary, #1f2328);
  font-size: 12.5px;
}
"""


DSH_CLIENT_TEMPLATE = r"""window.__ModuleLoader__.load({
  id: @@PKG_NAME@@,
  factory: (require) => {
    var module = { exports: {} };
    var exports = module.exports;
    Object.defineProperty(exports, Symbol.toStringTag, { value: "Module" });

    const React = require("react");
    const BUNDLE = @@BUNDLE_JSON@@;
    const SKIN_CSS = @@SKIN_CSS_JSON@@;
    const PKG_ID = @@PKG_NAME@@;

    const K_ENABLED = "y2k.dsh.enabled";
    const K_THEME = "y2k.dsh.theme";
    const K_NICK = "y2k.dsh.nick";
    const K_BUILD = "y2k.dsh.buildId";

    function lsGet(k) {
      try { return localStorage.getItem(k); } catch { return null; }
    }
    function lsSet(k, v) {
      try { localStorage.setItem(k, String(v)); } catch {}
    }

    function createStore() {
      const prevBuild = lsGet(K_BUILD);
      const isFreshInstall = String(BUNDLE.buildId) !== String(prevBuild);
      let enabled = true;
      let themeId = BUNDLE.activeTheme || "qq2006-classic";
      let nick = BUNDLE.nick || "涐";

      if (!isFreshInstall) {
        const savedEn = lsGet(K_ENABLED);
        if (savedEn === "0" || savedEn === "false") enabled = false;
        const savedT = lsGet(K_THEME);
        if (savedT && BUNDLE.themes[savedT]) themeId = savedT;
        const savedN = lsGet(K_NICK);
        if (savedN && savedN.trim()) nick = savedN.trim();
      } else {
        lsSet(K_BUILD, BUNDLE.buildId);
        lsSet(K_ENABLED, "1");
        lsSet(K_THEME, themeId);
        lsSet(K_NICK, nick);
      }

      const listeners = new Set();
      const emit = () => { for (const fn of [...listeners]) { try { fn(); } catch {} } };
      return {
        get: () => ({ enabled, themeId, nick }),
        subscribe: (fn) => { listeners.add(fn); return () => listeners.delete(fn); },
        setTheme: (id) => {
          if (!BUNDLE.themes[id]) return;
          themeId = id;
          enabled = true;
          lsSet(K_THEME, id);
          lsSet(K_ENABLED, "1");
          emit();
        },
        setEnabled: (v) => {
          enabled = !!v;
          lsSet(K_ENABLED, enabled ? "1" : "0");
          emit();
        },
        setNick: (v) => {
          const clean = String(v || "").trim().slice(0, 16) || "涐";
          nick = clean;
          lsSet(K_NICK, clean);
          emit();
        },
      };
    }

    function resolveMode(themeSvc) {
      try {
        if (themeSvc && typeof themeSvc.getTheme === "function") {
          const snap = themeSvc.getTheme();
          if (snap && snap.active && (snap.active.colorScheme === "dark" || snap.active.colorScheme === "light")) {
            return snap.active.colorScheme;
          }
        }
      } catch {}
      if (typeof document !== "undefined") {
        if (document.documentElement.hasAttribute("data-ds-dark-theme")) return "dark";
        const cs = document.documentElement.style.colorScheme;
        if (cs === "dark") return "dark";
      }
      return "light";
    }

    function isLightHex(hex) {
      const s = String(hex || "").trim().replace(/^#/, "");
      const full = s.length === 3 ? s.split("").map((c) => c + c).join("") : s;
      if (full.length !== 6) return true;
      const r = parseInt(full.slice(0, 2), 16);
      const g = parseInt(full.slice(2, 4), 16);
      const b = parseInt(full.slice(4, 6), 16);
      return (0.299 * r + 0.587 * g + 0.114 * b) >= 140;
    }

    function applyCssVars(theme, mode) {
      const root = document.documentElement;
      const vars = theme[mode] || theme.light;
      root.classList.add("y2k-dsh-skin");
      root.setAttribute("data-y2k-theme", theme.id);
      root.setAttribute("data-y2k-mode", mode);
      root.setAttribute("data-y2k-title-light", isLightHex(vars["title-fg"]) ? "1" : "0");
      for (const [k, v] of Object.entries(vars)) {
        root.style.setProperty("--q-" + k, String(v));
      }
    }

    function clearCssVars() {
      const root = document.documentElement;
      root.classList.remove("y2k-dsh-skin");
      root.removeAttribute("data-y2k-theme");
      root.removeAttribute("data-y2k-mode");
      root.removeAttribute("data-y2k-title-light");
      const sample = BUNDLE.themes[BUNDLE.order[0]].light;
      for (const k of Object.keys(sample)) {
        root.style.removeProperty("--q-" + k);
      }
    }

    function removeInjectedDom() {
      for (const id of ["y2k-dsh-profile", "y2k-dsh-widget", "y2k-dsh-infobar", "y2k-dsh-title", "y2k-dsh-switcher"]) {
        const el = document.getElementById(id);
        if (el) el.remove();
      }
      document.querySelectorAll(".y2k-dsh-row-av").forEach((n) => n.remove());
      document.querySelectorAll("[data-y2k-prefix]").forEach((n) => n.removeAttribute("data-y2k-prefix"));
    }

    function formatNick(theme, mode, nick) {
      const baseNick = BUNDLE.nick || "涐";
      const tmpl = mode === "dark" ? theme.nickDark : theme.nickLight;
      if (nick === baseNick) return tmpl;
      if (tmpl && tmpl.includes(baseNick)) return tmpl.replace(baseNick, nick);
      return nick;
    }

    function syncProfileCard(theme, mode, nick) {
      const newSessRow = document.querySelector('[class*="_sidebarCol"] [class*="_newSessionRow"]');
      if (!newSessRow || !newSessRow.parentElement) return;
      let card = document.getElementById("y2k-dsh-profile");
      if (!card) {
        card = document.createElement("div");
        card.id = "y2k-dsh-profile";
        card.innerHTML =
          '<div class="y2k-av-wrap">' +
            '<img class="y2k-av" alt="" />' +
            '<img class="y2k-online" alt="" />' +
          '</div>' +
          '<div class="y2k-meta">' +
            '<div class="y2k-nick-row"><span class="y2k-nick"></span></div>' +
            '<div class="y2k-levels"></div>' +
            '<div class="y2k-sign"></div>' +
          '</div>';
      }
      if (card.parentElement !== newSessRow.parentElement || card.nextElementSibling !== newSessRow) {
        newSessRow.parentElement.insertBefore(card, newSessRow);
      }
      const av = card.querySelector(".y2k-av");
      if (av && theme.avatar && av.getAttribute("src") !== theme.avatar) av.setAttribute("src", theme.avatar);
      const on = card.querySelector(".y2k-online");
      if (on && BUNDLE.icons.online && on.getAttribute("src") !== BUNDLE.icons.online) on.setAttribute("src", BUNDLE.icons.online);
      const nickEl = card.querySelector(".y2k-nick");
      const displayNick = formatNick(theme, mode, nick);
      if (nickEl && nickEl.textContent !== displayNick) nickEl.textContent = displayNick;
      const lv = card.querySelector(".y2k-levels");
      if (lv && lv.childElementCount === 0) {
        const seq = [BUNDLE.icons.vip, BUNDLE.icons.sun, BUNDLE.icons.moon, BUNDLE.icons.moon, BUNDLE.icons.star];
        for (const src of seq) {
          if (!src) continue;
          const img = document.createElement("img");
          img.src = src;
          img.alt = "";
          lv.appendChild(img);
        }
      }
      const signEl = card.querySelector(".y2k-sign");
      if (signEl && signEl.textContent !== theme.sign) signEl.textContent = theme.sign;
    }

    function syncSidebarWidget(theme) {
      const foot = document.querySelector('[class*="_sidebarCol"] [class*="_footArea"]');
      const existing = document.getElementById("y2k-dsh-widget");
      if (theme.id !== "qqfarm" && theme.id !== "qqpet") {
        if (existing) existing.remove();
        return;
      }
      if (!foot || !foot.parentElement) return;
      let w = existing;
      if (!w) {
        w = document.createElement("div");
        w.id = "y2k-dsh-widget";
        foot.parentElement.insertBefore(w, foot);
      } else if (w.nextElementSibling !== foot) {
        foot.parentElement.insertBefore(w, foot);
      }
      const key = theme.id;
      if (w.dataset.kind === key) return;
      w.dataset.kind = key;
      if (key === "qqpet") {
        w.innerHTML =
          (BUNDLE.icons.pet ? '<img src="' + BUNDLE.icons.pet + '" alt="" />' : "") +
          '<div class="y2k-w-body">' +
            '<div class="y2k-w-title">Q宠企鹅 · 打工中 Lv.18</div>' +
            '<div class="y2k-w-sub">饱食度 82% · 心情 开心</div>' +
            '<div class="y2k-w-bar"><div class="y2k-w-fill" style="width:82%"></div></div>' +
          '</div>';
      } else {
        w.innerHTML =
          '<div style="font-size:20px;line-height:1;flex-shrink:0">🌾</div>' +
          '<div class="y2k-w-body">' +
            '<div class="y2k-w-title">QQ农场 · 牧场值 1024</div>' +
            '<div class="y2k-w-sub">白萝卜 12 分钟后成熟 · 记得收菜</div>' +
            '<div class="y2k-w-bar"><div class="y2k-w-fill" style="width:74%"></div></div>' +
          '</div>';
      }
    }

    function syncTreeDecor(theme) {
      const tree = document.querySelector('[data-sidebar-scrollport] [role="tree"]');
      if (!tree) return;
      const groups = tree.querySelectorAll('[role="treeitem"][data-row-key^="workspace:"], [role="treeitem"][data-row-key="ungrouped"]');
      groups.forEach((g) => {
        let pfx = theme.groupPrefix || "▾ ";
        if (pfx.trim() === "▾") {
          pfx = g.getAttribute("aria-expanded") === "false" ? "▸ " : "▾ ";
        }
        if (g.getAttribute("data-y2k-prefix") !== pfx) {
          g.setAttribute("data-y2k-prefix", pfx);
        }
      });
      const rows = tree.querySelectorAll('[role="treeitem"][data-row-key^="session:"]');
      const pool = theme.rowAvatars && theme.rowAvatars.length ? theme.rowAvatars : [theme.avatar];
      // 从 pool[1] 开始轮换，避免第一个会话头像与上方个人资料卡头像（pool[0]）重复
      const offset = pool.length > 1 ? 1 : 0;
      rows.forEach((row, idx) => {
        const src = pool[(idx + offset) % pool.length];
        if (!src) return;
        let av = row.querySelector(":scope > .y2k-dsh-row-av");
        if (!av) {
          av = document.createElement("img");
          av.className = "y2k-dsh-row-av";
          av.alt = "";
          row.insertBefore(av, row.firstChild);
        }
        if (av.getAttribute("src") !== src) av.setAttribute("src", src);
      });
    }

    function syncHeaderAndInfobar(theme) {
      const header = document.querySelector('header[class*="_header"]');
      if (header) {
        const isBlank = /headerBlank/.test(String(header.className || ""));
        let titleEl = document.getElementById("y2k-dsh-title");
        if (isBlank) {
          if (!titleEl) {
            titleEl = document.createElement("div");
            titleEl.id = "y2k-dsh-title";
            titleEl.innerHTML = (BUNDLE.icons.qq ? '<img alt="" src="' + BUNDLE.icons.qq + '" />' : "") + "<span></span>";
            header.appendChild(titleEl);
          } else if (titleEl.parentElement !== header) {
            header.appendChild(titleEl);
          }
          const span = titleEl.querySelector("span");
          if (span && span.textContent !== theme.title) span.textContent = theme.title;
        } else if (titleEl) {
          titleEl.remove();
        }
      }

      const convRegion = document.querySelector("[data-conversation-region]");
      const convRoot = convRegion ? convRegion.parentElement : null;
      if (convRoot && convRegion) {
        let bar = document.getElementById("y2k-dsh-infobar");
        if (!bar) {
          bar = document.createElement("div");
          bar.id = "y2k-dsh-infobar";
          bar.innerHTML = '<span class="y2k-ib-dot"></span><span class="y2k-ib-text"></span>';
        }
        if (bar.parentElement !== convRoot || bar.nextElementSibling !== convRegion) {
          convRoot.insertBefore(bar, convRegion);
        }
        const txt = bar.querySelector(".y2k-ib-text");
        if (txt && txt.textContent !== theme.infobar) txt.textContent = theme.infobar;
      }
    }

    function positionSwitcher(sw) {
      if (!sw) return;
      const vw = window.innerWidth || 1440;
      const header = document.querySelector('header[class*="_header"]');
      const hdrRect = header ? header.getBoundingClientRect() : null;
      const rightEdge = hdrRect && hdrRect.width > 0 ? hdrRect.right : vw;
      let rightPx = Math.round(vw - rightEdge) + 52;
      if (header) {
        const isBlank = /headerBlank/.test(String(header.className || ""));
        if (isBlank) {
          const corner = header.querySelector("[data-conversation-header-corner]");
          if (corner) {
            const r = corner.getBoundingClientRect();
            if (r.width > 0) rightPx = Math.max(Math.round(vw - rightEdge) + 46, Math.round(vw - r.left) + 10);
          }
        } else {
          // Chat view: stay cleanly left of header utilities/actions and corner button inside header
          let leftmostRightControl = rightEdge - 48;
          const candidates = header.querySelectorAll('[data-conversation-header-corner], [class*="_headerActions"], [class*="_headerUtilities"]');
          candidates.forEach((el) => {
            const r = el.getBoundingClientRect();
            if (r.width > 0 && r.top < 46 && r.left > (hdrRect ? hdrRect.left : 0) + (hdrRect ? hdrRect.width * 0.45 : vw * 0.5)) {
              if (r.left < leftmostRightControl) leftmostRightControl = r.left;
            }
          });
          rightPx = Math.max(Math.round(vw - rightEdge) + 48, Math.round(vw - leftmostRightControl) + 12);
        }
      }
      sw.style.right = rightPx + "px";
    }

    function syncSwitcher(store, themeSvc, theme, mode) {
      let sw = document.getElementById("y2k-dsh-switcher");
      if (!sw) {
        sw = document.createElement("div");
        sw.id = "y2k-dsh-switcher";
        sw.innerHTML =
          '<button id="y2k-dsh-sw-btn" type="button">' +
            '<span class="y2k-dot"></span>' +
            '<span class="y2k-sw-label"></span>' +
            '<span style="opacity:.7">▾</span>' +
          '</button>' +
          '<div id="y2k-dsh-sw-panel">' +
            '<div class="y2k-sw-head">' +
              '<span>Y2K 怀旧皮肤 (9)</span>' +
              '<div class="y2k-sw-mode">' +
                '<button type="button" data-mode="light">☀ 浅色</button>' +
                '<button type="button" data-mode="dark">☾ 深色</button>' +
              '</div>' +
            '</div>' +
            '<div class="y2k-sw-list"></div>' +
            '<div class="y2k-sw-foot">' +
              '<button type="button" class="y2k-sw-restore">还原官方原版</button>' +
            '</div>' +
          '</div>';
        document.body.appendChild(sw);

        const btn = sw.querySelector("#y2k-dsh-sw-btn");
        const panel = sw.querySelector("#y2k-dsh-sw-panel");
        btn.addEventListener("click", (e) => {
          e.stopPropagation();
          panel.classList.toggle("open");
        });
        document.addEventListener("click", (e) => {
          if (!sw.contains(e.target)) panel.classList.remove("open");
        });
        sw.querySelectorAll(".y2k-sw-mode button").forEach((mb) => {
          mb.addEventListener("click", (e) => {
            e.stopPropagation();
            const m = mb.getAttribute("data-mode");
            if (themeSvc && typeof themeSvc.setTheme === "function") {
              try { themeSvc.setTheme(m); } catch {}
            }
          });
        });
        const listEl = sw.querySelector(".y2k-sw-list");
        for (const tid of BUNDLE.order) {
          const item = BUNDLE.themes[tid];
          const b = document.createElement("button");
          b.type = "button";
          b.className = "y2k-sw-item";
          b.dataset.tid = tid;
          b.innerHTML =
            '<span class="y2k-dot" style="background:' + item.swatch + '"></span>' +
            '<span>' + item.label + '</span>' +
            '<span class="y2k-sw-era">' + item.era + '</span>';
          b.addEventListener("click", (e) => {
            e.stopPropagation();
            store.setTheme(tid);
            panel.classList.remove("open");
          });
          listEl.appendChild(b);
        }
        sw.querySelector(".y2k-sw-restore").addEventListener("click", (e) => {
          e.stopPropagation();
          panel.classList.remove("open");
          store.setEnabled(false);
        });
      }

      const dot = sw.querySelector("#y2k-dsh-sw-btn .y2k-dot");
      if (dot) dot.style.background = theme.swatch;
      const lbl = sw.querySelector("#y2k-dsh-sw-btn .y2k-sw-label");
      if (lbl) lbl.textContent = theme.label;
      sw.querySelectorAll(".y2k-sw-mode button").forEach((mb) => {
        mb.classList.toggle("active", mb.getAttribute("data-mode") === mode);
      });
      sw.querySelectorAll(".y2k-sw-item").forEach((it) => {
        it.classList.toggle("active", it.dataset.tid === theme.id);
      });
      positionSwitcher(sw);
    }

    function SettingsSection({ store }) {
      const [snap, setSnap] = React.useState(() => store.get());
      React.useEffect(() => store.subscribe(() => setSnap(store.get())), [store]);
      const [nickDraft, setNickDraft] = React.useState(snap.nick);
      React.useEffect(() => setNickDraft(snap.nick), [snap.nick]);

      return React.createElement("div", { className: "y2k-set-wrap" },
        React.createElement("div", { className: "y2k-set-head" },
          React.createElement("div", null,
            React.createElement("div", { className: "y2k-set-title" }, "Y2K 怀旧皮肤（2006–2010 QQ）"),
            React.createElement("div", { className: "y2k-set-sub" }, "9 套经典皮肤，自动跟随上方「浅色 / 深色 / 跟随系统」切换。"),
          ),
          React.createElement("button", {
            type: "button",
            className: "y2k-set-card",
            "data-active": String(!snap.enabled),
            onClick: () => store.setEnabled(!snap.enabled),
          }, snap.enabled ? "还原官方原版" : "重新开启皮肤"),
        ),
        React.createElement("div", { className: "y2k-set-grid" },
          BUNDLE.order.map((tid) => {
            const item = BUNDLE.themes[tid];
            return React.createElement("button", {
              key: tid,
              type: "button",
              className: "y2k-set-card",
              "data-active": String(snap.enabled && snap.themeId === tid),
              onClick: () => store.setTheme(tid),
            },
              React.createElement("span", { className: "y2k-set-swatch", style: { background: item.swatch } }),
              React.createElement("span", null, item.label),
            );
          }),
        ),
        React.createElement("div", { className: "y2k-set-nick-row" },
          React.createElement("span", null, "QQ 资料卡昵称："),
          React.createElement("input", {
            type: "text",
            className: "y2k-set-nick-input",
            value: nickDraft,
            maxLength: 16,
            onChange: (e) => { setNickDraft(e.target.value); store.setNick(e.target.value); },
          }),
        ),
      );
    }

    function apply(ctx) {
      if (typeof document === "undefined") return;
      const themeSvc = ctx.get ? (ctx.get("theme") ?? ctx.theme) : ctx.theme;
      const slots = ctx.get ? (ctx.get("slots") ?? ctx.slots) : ctx.slots;
      const store = createStore();

      ctx.effect(() => {
        const tag = document.createElement("style");
        tag.dataset.plugin = PKG_ID;
        tag.dataset.pluginCss = PKG_ID + "/skin.css";
        tag.textContent = SKIN_CSS;
        document.head.appendChild(tag);
        return () => tag.remove();
      });

      if (BUNDLE.forceMode && themeSvc && typeof themeSvc.setTheme === "function") {
        const appliedKey = "y2k.dsh.forceModeApplied." + BUNDLE.buildId;
        if (!lsGet(appliedKey)) {
          lsSet(appliedKey, "1");
          try { themeSvc.setTheme(BUNDLE.forceMode); } catch {}
        }
      }

      let overrideDispose = null;
      let lastTokenTheme = null;
      let rafId = 0;

      const syncDom = () => {
        const st = store.get();
        if (!st.enabled) return;
        const theme = BUNDLE.themes[st.themeId] || BUNDLE.themes["qq2006-classic"];
        const mode = resolveMode(themeSvc);
        applyCssVars(theme, mode);
        syncProfileCard(theme, mode, st.nick);
        syncSidebarWidget(theme);
        syncTreeDecor(theme);
        syncHeaderAndInfobar(theme);
        syncSwitcher(store, themeSvc, theme, mode);
      };

      const scheduleDom = () => {
        if (rafId) return;
        rafId = requestAnimationFrame(() => {
          rafId = 0;
          syncDom();
        });
      };

      const syncAll = () => {
        const st = store.get();
        if (!st.enabled) {
          if (overrideDispose) {
            try { overrideDispose(); } catch {}
            overrideDispose = null;
          }
          lastTokenTheme = null;
          clearCssVars();
          removeInjectedDom();
          return;
        }
        const theme = BUNDLE.themes[st.themeId] || BUNDLE.themes["qq2006-classic"];
        if (themeSvc && typeof themeSvc.overrideTokens === "function" && lastTokenTheme !== theme.id) {
          if (overrideDispose) {
            try { overrideDispose(); } catch {}
            overrideDispose = null;
          }
          try {
            overrideDispose = themeSvc.overrideTokens(PKG_ID, theme.dswTokens);
            lastTokenTheme = theme.id;
          } catch {}
        }
        syncDom();
      };

      const mo = new MutationObserver(() => {
        if (store.get().enabled) scheduleDom();
      });
      mo.observe(document.body, { childList: true, subtree: true, attributes: true, attributeFilter: ["class", "aria-selected", "data-sidebar-collapsed"] });

      const onResize = () => {
        const sw = document.getElementById("y2k-dsh-switcher");
        if (sw) positionSwitcher(sw);
      };
      window.addEventListener("resize", onResize);

      ctx.effect(() => {
        const stopStore = store.subscribe(syncAll);
        const stopTheme = typeof ctx.on === "function" ? ctx.on("theme/change", () => scheduleDom()) : null;
        return () => {
          stopStore();
          if (typeof stopTheme === "function") stopTheme();
          mo.disconnect();
          window.removeEventListener("resize", onResize);
          if (rafId) cancelAnimationFrame(rafId);
          if (overrideDispose) {
            try { overrideDispose(); } catch {}
            overrideDispose = null;
          }
          clearCssVars();
          removeInjectedDom();
        };
      });

      syncAll();

      if (slots && typeof slots.inject === "function") {
        try {
          slots.inject("settings.general.item", () => slots.register(
            { name: "settings.general.item", id: "y2k-agent-themes", order: 12, label: "Y2K 怀旧皮肤" },
            function Y2kSettingsGeneralRow() {
              return React.createElement(SettingsSection, { store });
            },
          ));
        } catch {}
      }
    }

    exports.apply = apply;
    return module.exports;
  },
});
"""


def write_plugin_package(out_dir, active_theme='qq2006-classic', nick='涐', force_mode=None):
    """Build the self-contained Cordis DSH plugin package into out_dir."""
    os.makedirs(out_dir, exist_ok=True)
    bundle = build_bundle(active_theme=active_theme, nick=nick, force_mode=force_mode)

    pkg_json = {
        'name': PKG_NAME,
        'version': PLUGIN_VERSION,
        'description': 'Y2K Agent Themes (2006-2010 QQ / QZone / QQ Farm / QQ Pet) full skin pack for DeepSeek Harness',
        'private': True,
        'type': 'module',
        'main': './index.js',
        'exports': {
            '.': './index.js',
            './client': './client.js',
            './cordis.patch.yml': './cordis.patch.yml',
            './package.json': './package.json',
        },
        'dsh': {
            'bundle': {
                'patch': './cordis.patch.yml',
            },
            'client': {
                'platform': 'web',
                'inject': [
                    '@deepseek-ai/dsh-client-ui-theme',
                    '@deepseek-ai/dsh-client-locale',
                    '@deepseek-ai/dsh-client-ui-settings',
                ],
            },
        },
    }

    dsh_plugin_json = {
        'id': PLUGIN_ID,
        'version': PLUGIN_VERSION,
        'main': 'index.js',
        'description': 'Y2K Agent Themes: 9 retro 2006-2010 QQ skins (light + dark) for DeepSeek Harness.',
        'engines': {'dsh': '>=0.1.0'},
        'contributes': {'tools': [], 'skills': []},
    }

    cordis_patch = (
        f'# y2k-agent-themes Cordis bundle patch\n'
        f'- insert:\n'
        f'    - id: {PLUGIN_ID}\n'
        f"      name: '{PKG_NAME}'\n"
    )

    index_js = (
        '// Node host half of y2k-agent-themes-dsh (pure UI skin plugin; browser half is ./client.js)\n'
        'export function apply() {}\n'
    )

    client_js = (
        DSH_CLIENT_TEMPLATE
        .replace('@@PKG_NAME@@', json.dumps(PKG_NAME))
        .replace('@@BUNDLE_JSON@@', json.dumps(bundle, ensure_ascii=False))
        .replace('@@SKIN_CSS_JSON@@', json.dumps(DSH_SKIN_CSS, ensure_ascii=False))
    )

    with open(os.path.join(out_dir, 'package.json'), 'w', encoding='utf8') as f:
        json.dump(pkg_json, f, indent=2, ensure_ascii=False)
        f.write('\n')
    with open(os.path.join(out_dir, 'dsh.plugin.json'), 'w', encoding='utf8') as f:
        json.dump(dsh_plugin_json, f, indent=2, ensure_ascii=False)
        f.write('\n')
    with open(os.path.join(out_dir, 'cordis.patch.yml'), 'w', encoding='utf8') as f:
        f.write(cordis_patch)
    with open(os.path.join(out_dir, 'index.js'), 'w', encoding='utf8') as f:
        f.write(index_js)
    with open(os.path.join(out_dir, 'client.js'), 'w', encoding='utf8') as f:
        f.write(client_js)

    return {
        'pluginDir': out_dir,
        'packageName': PKG_NAME,
        'theme': active_theme,
        'nick': nick,
        'clientBytes': len(client_js.encode('utf8')),
    }


def _find_dsh_bin():
    found = shutil.which('dsh')
    if found:
        return found
    for cand in ('/usr/local/bin/dsh', '/opt/homebrew/bin/dsh'):
        if os.path.exists(cand):
            return cand
    return None


def _resolve_profiles(profile_arg):
    profiles_dir = os.path.join(_dsh_home(), 'profiles')
    if profile_arg == 'both':
        picked = [p for p in ('desktop', 'web') if os.path.isdir(os.path.join(profiles_dir, p))]
        return picked or ['desktop']
    return [profile_arg]


def _profile_dir(profile):
    return os.path.join(_dsh_home(), 'profiles', profile)


def _profile_pkg_path(profile):
    return os.path.join(_profile_dir(profile), 'package.json')


def _update_profile_manifest(profile, present, plugin_dir=None, touch_dep=False):
    pkg_path = _profile_pkg_path(profile)
    if not os.path.exists(pkg_path):
        return False
    with open(pkg_path, 'r', encoding='utf8') as f:
        data = json.load(f)
    changed = False
    if touch_dep:
        deps = data.setdefault('dependencies', {})
        if present and plugin_dir:
            spec = f'link:{os.path.abspath(plugin_dir)}'
            if deps.get(PKG_NAME) != spec:
                deps[PKG_NAME] = spec
                changed = True
        elif not present and PKG_NAME in deps:
            del deps[PKG_NAME]
            changed = True
    bundles = data.setdefault('dsh', {}).setdefault('profile', {}).setdefault('bundles', [])
    if present and PKG_NAME not in bundles:
        bundles.append(PKG_NAME)
        changed = True
    elif not present and PKG_NAME in bundles:
        bundles[:] = [b for b in bundles if b != PKG_NAME]
        changed = True
    if changed:
        tmp = pkg_path + '.y2k.tmp'
        with open(tmp, 'w', encoding='utf8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
            f.write('\n')
        os.replace(tmp, pkg_path)
    return changed


def _link_local_fallback(profile, plugin_dir):
    """Fallback when pnpm in a profile fails due to unrelated offline/remote tarballs."""
    pdir = _profile_dir(profile)
    nm = os.path.join(pdir, 'node_modules')
    os.makedirs(nm, exist_ok=True)
    link_path = os.path.join(nm, PKG_NAME)
    abs_dir = os.path.abspath(plugin_dir)
    if os.path.islink(link_path) or os.path.exists(link_path):
        if os.path.islink(link_path):
            os.unlink(link_path)
        elif os.path.isdir(link_path):
            shutil.rmtree(link_path)
        else:
            os.remove(link_path)
    os.symlink(abs_dir, link_path)
    _update_profile_manifest(profile, True, plugin_dir=abs_dir, touch_dep=True)


def _unlink_local_fallback(profile):
    link_path = os.path.join(_profile_dir(profile), 'node_modules', PKG_NAME)
    if os.path.islink(link_path):
        os.unlink(link_path)
    elif os.path.isdir(link_path):
        shutil.rmtree(link_path)
    _update_profile_manifest(profile, False, touch_dep=True)


def install_into_profiles(plugin_dir, profiles):
    dsh_bin = _find_dsh_bin()
    if not dsh_bin:
        sys.exit('未找到 `dsh` 命令。请先安装 DeepSeek Harness（Desktop 或 CLI），或使用 --build-only 只构建插件包。')
    abs_dir = os.path.abspath(plugin_dir)
    results = []
    for prof in profiles:
        # 优先 --offline（毫秒级本地链接，避免重新拉取 profile 里其他远端插件超时）
        ok = False
        skip_online = False
        try:
            proc = subprocess.run(
                [dsh_bin, 'plugin', '--profile', prof, 'add', '--offline', f'link:{abs_dir}'],
                capture_output=True, text=True, timeout=15,
            )
            if proc.returncode == 0:
                ok = True
            elif 'ERR_PNPM_NO_OFFLINE_TARBALL' in (proc.stderr or '') + (proc.stdout or ''):
                # profile 中含未缓存的远端 .tgz 依赖，跳过漫长的全量联网重试，直接本地链接
                skip_online = True
        except subprocess.TimeoutExpired:
            pass
        if not ok and not skip_online:
            try:
                proc = subprocess.run(
                    [dsh_bin, 'plugin', '--profile', prof, 'add', f'link:{abs_dir}'],
                    capture_output=True, text=True, timeout=18,
                )
                ok = proc.returncode == 0
            except subprocess.TimeoutExpired:
                ok = False
        if ok:
            _update_profile_manifest(prof, True, plugin_dir=abs_dir, touch_dep=False)
        else:
            _link_local_fallback(prof, abs_dir)
        results.append(prof)
    return results


def uninstall_from_profiles(profiles):
    dsh_bin = _find_dsh_bin()
    removed = []
    for prof in profiles:
        pkg_path = _profile_pkg_path(prof)
        if not os.path.exists(pkg_path):
            continue
        with open(pkg_path, 'r', encoding='utf8') as f:
            data = json.load(f)
        in_deps = PKG_NAME in (data.get('dependencies') or {})
        in_bundles = PKG_NAME in (((data.get('dsh') or {}).get('profile') or {}).get('bundles') or [])
        link_exists = os.path.lexists(os.path.join(_profile_dir(prof), 'node_modules', PKG_NAME))
        if not in_deps and not in_bundles and not link_exists:
            continue
        ok = False
        if dsh_bin and in_deps:
            for cmd, timeout_s in (
                ([dsh_bin, 'plugin', '--profile', prof, 'remove', '--offline', PKG_NAME], 15),
                ([dsh_bin, 'plugin', '--profile', prof, 'remove', PKG_NAME], 18),
            ):
                try:
                    proc = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout_s)
                    if proc.returncode == 0:
                        ok = True
                        break
                except subprocess.TimeoutExpired:
                    continue
        if ok:
            _update_profile_manifest(prof, False, touch_dep=False)
        else:
            _unlink_local_fallback(prof)
        removed.append(prof)
    return removed


def status_report(profiles):
    dsh_bin = _find_dsh_bin()
    prof_info = {}
    for prof in profiles:
        pkg_path = _profile_pkg_path(prof)
        if not os.path.exists(pkg_path):
            prof_info[prof] = {'exists': False, 'installed': False, 'bundled': False}
            continue
        with open(pkg_path, 'r', encoding='utf8') as f:
            data = json.load(f)
        deps = data.get('dependencies') or {}
        bundles = ((data.get('dsh') or {}).get('profile') or {}).get('bundles') or []
        prof_info[prof] = {
            'exists': True,
            'installed': PKG_NAME in deps,
            'spec': deps.get(PKG_NAME),
            'bundled': PKG_NAME in bundles,
        }
    return {
        'dshBin': dsh_bin,
        'dshHome': _dsh_home(),
        'pluginDir': _default_plugin_dir(),
        'pluginBuilt': os.path.exists(os.path.join(_default_plugin_dir(), 'client.js')),
        'profiles': prof_info,
    }


def main(argv=None):
    ap = argparse.ArgumentParser(description='DeepSeek Harness (dsh) Y2K 完整 QQ 皮肤插件构建与安装器')
    ap.add_argument('--theme', default='qq2006-classic', choices=THEME_ORDER, help='默认启用主题（9 套均已打包可随时切换）')
    ap.add_argument('--appearance', choices=('light', 'dark', 'system'), help='首次启用时切换 DSH 外观模式')
    ap.add_argument('--me', default='涐', help='QQ 资料卡昵称')
    ap.add_argument('--dsh-profile', default='both', help='目标 DSH profile：both（默认，自动检测 desktop/web）、desktop、web 或自定义名称')
    ap.add_argument('--out', help='插件输出目录（默认 ~/.cache/y2k-agent-themes/dsh-plugin）')
    ap.add_argument('--build-only', action='store_true', help='仅生成插件包，不安装到 DSH profile')
    ap.add_argument('--status', action='store_true', help='只读检查插件安装状态')
    ap.add_argument('--uninstall', '--restore', dest='uninstall', action='store_true', help='从 DSH profile 卸载皮肤插件并恢复原版')
    a = ap.parse_args(argv)

    profiles = _resolve_profiles(a.dsh_profile)

    if a.status:
        print(json.dumps(status_report(profiles), ensure_ascii=False, indent=2))
        return

    if a.uninstall:
        removed = uninstall_from_profiles(profiles)
        if removed:
            print(f'已从 DSH profile（{", ".join(removed)}）卸载 {PKG_NAME}。重启 DeepSeek Harness 或刷新 dsh web 即恢复官方原版。')
        else:
            print('未在目标 DSH profile 中发现已安装的 Y2K 皮肤插件。')
        return

    plugin_dir = os.path.abspath(a.out or _default_plugin_dir())
    info = write_plugin_package(plugin_dir, active_theme=a.theme, nick=a.me, force_mode=a.appearance)
    kb = info['clientBytes'] / 1024.0
    print(f'已生成 DSH Cordis 插件包：{plugin_dir}（client.js {kb:.1f} KB，内含全部 9 套皮肤）')

    if a.build_only:
        print(f'手动安装命令：dsh plugin --profile desktop add link:{plugin_dir}')
        return

    installed = install_into_profiles(plugin_dir, profiles)
    print(f'已安装到 DSH profile：{", ".join(installed)}（默认皮肤：{THEME_META[a.theme]["label"]}）')
    print('重启 DeepSeek Harness 桌面版或重新运行 `dsh web` 即可生效；界面右上角或「设置 → 通用」可随时切换 9 套皮肤与浅/深色。')


if __name__ == '__main__':
    main()
