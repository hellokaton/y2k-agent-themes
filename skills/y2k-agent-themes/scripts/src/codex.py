#!/usr/bin/env python3
"""Codex Desktop 配色版主题导出器 & 安装器（纯标准库，零 Pillow / 零外部素材依赖）。

用法：
  python3 src/codex.py --export --out DIR              导出全部 9 套（JSON + codex-theme-v1 分享串）
  python3 src/codex.py --share qq2006-classic          输出单套主题的浅/深色 codex-theme-v1 分享串
  python3 src/codex.py --apply qq2006-classic          写入 ~/.codex/config.toml（保留其他配置与字体）
  python3 src/codex.py --uninstall                     从 ~/.codex/config.toml 移除 Y2K 主题配色

Codex Desktop（com.openai.codex）仅支持官方 Chrome Theme 配色与代码高亮主题，不支持注入 CSS。
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import palettes as P_BASE
import palettes_concepts as P_CONCEPTS
import palettes_v2 as P_V2
import palettes_zangai as P_ZANGAI

try:
    import tomllib  # Python 3.11+
except ImportError:  # pragma: no cover
    tomllib = None

HEX_RE = re.compile(r'^#[0-9a-fA-F]{6}$')
SHARE_PREFIX = 'codex-theme-v1:'

# Codex Desktop 官方支持的代码高亮主题及其变体（校验自 com.openai.codex）
VALID_CODE_THEMES = {
    'ayu': ('dark',),
    'catppuccin': ('dark', 'light'),
    'absolutely': ('dark', 'light'),
    'codex': ('dark', 'light'),
    'dracula': ('dark',),
    'everforest': ('dark', 'light'),
    'github': ('dark', 'light'),
    'gruvbox': ('dark', 'light'),
    'linear': ('dark', 'light'),
    'lobster': ('dark',),
    'material': ('dark',),
    'matrix': ('dark',),
    'monokai': ('dark',),
    'night-owl': ('dark',),
    'nord': ('dark',),
    'notion': ('dark', 'light'),
    'og': ('dark',),
    'oscurange': ('dark',),
    'one': ('dark', 'light'),
    'proof': ('light',),
    'raycast': ('dark', 'light'),
    'rose-pine': ('dark', 'light'),
    'sentry': ('dark',),
    'solarized': ('dark', 'light'),
    'tokyo-night': ('dark',),
    'temple': ('dark',),
    'vercel': ('dark', 'light'),
    'vscode-plus': ('dark', 'light'),
    'xcode': ('dark', 'light'),
}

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

THEME_LABELS = {
    'qq2006-classic': 'QQ2006 经典',
    'qq2007-hualun': 'QQ2007 华伦',
    'qq2008-sky': 'QQ2008 天空蓝',
    'qq-qzone-zangai': 'QQ空间 葬爱',
    'fzl-candy': '非主流 糖果',
    'qq2007-zangai-goth': '葬爱红',
    'qq2008-zangai-pink': '葬爱粉',
    'qqfarm': 'QQ农场',
    'qqpet': 'QQ宠物',
}

# 每套主题在 Codex Desktop 中的专属映射（底色、强调色、代码主题、对比度）
# 深色底色优先取各套主题的 frame 饱和深底，确保在 Codex Desktop 主界面一眼可辨、不与默认 #181818 混淆
CODEX_SPECS = {
    'qq2006-classic': {
        'light': dict(codeThemeId='github', surface='side-bg', accent='acc', diffAdded='me', diffRemoved='#c8283c', skill='peer', contrast=54),
        'dark': dict(codeThemeId='nord', surface='frame', accent='acc', diffAdded='me', diffRemoved='#f4728a', skill='peer', contrast=64),
    },
    'qq2007-hualun': {
        'light': dict(codeThemeId='github', surface='#e6f3fc', accent='acc', diffAdded='me', diffRemoved='#c8283c', skill='peer', contrast=52),
        'dark': dict(codeThemeId='night-owl', surface='frame', accent='acc', diffAdded='me', diffRemoved='#f4728a', skill='peer', contrast=64),
    },
    'qq2008-sky': {
        'light': dict(codeThemeId='vscode-plus', surface='#eaf6ff', accent='icon', diffAdded='me', diffRemoved='stop', skill='peer', contrast=52),
        'dark': dict(codeThemeId='tokyo-night', surface='#132638', accent='#6dc2fb', diffAdded='me', diffRemoved='stop', skill='peer', contrast=64),
    },
    'qq-qzone-zangai': {
        'light': dict(codeThemeId='rose-pine', surface='#f7e3f5', accent='acc', diffAdded='#1d7a46', diffRemoved='#c8283c', skill='peer', contrast=54),
        'dark': dict(codeThemeId='catppuccin', surface='frame', accent='#ff6ec7', diffAdded='#6fe0a8', diffRemoved='#ff8a9e', skill='peer', contrast=64),
    },
    'fzl-candy': {
        'light': dict(codeThemeId='catppuccin', surface='#ffe8f4', accent='tbmid', diffAdded='#1d7a46', diffRemoved='stop', skill='peer', contrast=54),
        'dark': dict(codeThemeId='dracula', surface='#1f161b', accent='#ff4d6d', diffAdded='#59d499', diffRemoved='#ff6378', skill='peer', contrast=64),
    },
    'qq2007-zangai-goth': {
        'light': dict(codeThemeId='rose-pine', surface='side-bg', accent='acc', diffAdded='st-done', diffRemoved='st-fail', skill='peer', contrast=56),
        'dark': dict(codeThemeId='dracula', surface='#1e0f13', accent='me', diffAdded='st-done', diffRemoved='st-fail', skill='peer', contrast=66),
    },
    'qq2008-zangai-pink': {
        'light': dict(codeThemeId='catppuccin', surface='side-bg', accent='acc', diffAdded='st-done', diffRemoved='st-fail', skill='peer', contrast=54),
        'dark': dict(codeThemeId='dracula', surface='#221024', accent='focus', diffAdded='st-done', diffRemoved='st-fail', skill='peer', contrast=64),
    },
    'qqfarm': {
        'light': dict(codeThemeId='everforest', surface='paper', accent='acc', diffAdded='me', diffRemoved='stop', skill='#2f7a1f', contrast=54),
        'dark': dict(codeThemeId='gruvbox', surface='#261c12', accent='#eba14a', diffAdded='me', diffRemoved='stop', skill='ico', contrast=64),
    },
    'qqpet': {
        'light': dict(codeThemeId='everforest', surface='side-bg', accent='icon', diffAdded='me', diffRemoved='stop', skill='acc', contrast=54),
        'dark': dict(codeThemeId='everforest', surface='#16240e', accent='icon', diffAdded='me', diffRemoved='stop', skill='acc', contrast=64),
    },
}


def _all_palettes():
    out = dict(P_BASE.THEMES)
    out.update(P_V2.THEMES_V2)
    out['qq2007-zangai-goth'] = dict(name=P_ZANGAI.NAME_GOTH, dark=P_ZANGAI.GOTH_DARK, light=P_ZANGAI.GOTH_LIGHT)
    out['qq2008-zangai-pink'] = dict(name=P_ZANGAI.NAME_PINK, dark=P_ZANGAI.PINK_DARK, light=P_ZANGAI.PINK_LIGHT)
    out.update(P_CONCEPTS.CONCEPTS)
    return out


def h6(c):
    c = c.strip().lstrip('#')
    if len(c) == 3:
        c = ''.join(x * 2 for x in c)
    return '#' + c.lower()


def _rgb(c):
    c = h6(c)[1:]
    return [int(c[i:i + 2], 16) for i in (0, 2, 4)]


def _rel_lum(c):
    def f(v):
        s = v / 255.0
        return s / 12.92 if s <= 0.03928 else ((s + 0.055) / 1.055) ** 2.4
    r, g, b = map(f, _rgb(c))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast_ratio(a, b):
    x, y = sorted((_rel_lum(a), _rel_lum(b)), reverse=True)
    return (x + 0.05) / (y + 0.05)


def ensure_contrast(fg, bg, dark, minimum):
    fg = h6(fg)
    bg = h6(bg)
    if contrast_ratio(fg, bg) >= minimum:
        return fg
    target = (255, 255, 255) if dark else (0, 0, 0)
    rgb = _rgb(fg)
    best = fg
    for step in range(1, 25):
        cand = '#%02x%02x%02x' % tuple(round(v + (tv - v) * step / 24) for v, tv in zip(rgb, target))
        best = cand
        if contrast_ratio(cand, bg) >= minimum:
            return cand
    return best


def _resolve_color(palette, key_or_hex, fallback):
    if key_or_hex.startswith('#'):
        return h6(key_or_hex)
    val = palette.get(key_or_hex) or fallback
    m = re.search(r'#[0-9a-fA-F]{3,6}\b', val)
    return h6(m.group(0)) if m else h6(fallback)


def build_variant(theme_id, variant, all_palettes=None):
    if variant not in ('light', 'dark'):
        raise ValueError(f'Unknown variant: {variant}')
    if all_palettes is None:
        all_palettes = _all_palettes()
    if theme_id not in CODEX_SPECS or theme_id not in all_palettes:
        raise ValueError(f'Unknown theme id: {theme_id}')

    p = all_palettes[theme_id][variant]
    spec = CODEX_SPECS[theme_id][variant]
    dark = variant == 'dark'

    code_theme_id = spec['codeThemeId']
    if code_theme_id not in VALID_CODE_THEMES or variant not in VALID_CODE_THEMES[code_theme_id]:
        raise ValueError(f'Invalid codeThemeId {code_theme_id!r} for variant {variant!r}')

    surface = _resolve_color(p, spec['surface'], '#101010' if dark else '#ffffff')
    ink = ensure_contrast(_resolve_color(p, 'text', '#fefefe' if dark else '#1a1a1a'), surface, dark, 7.0)
    accent = ensure_contrast(_resolve_color(p, spec['accent'], '#339cff'), surface, dark, 4.5)
    diff_added = ensure_contrast(_resolve_color(p, spec['diffAdded'], '#40c977' if dark else '#00a240'), surface, dark, 3.5)
    diff_removed = ensure_contrast(_resolve_color(p, spec['diffRemoved'], '#fa423e' if dark else '#ba2623'), surface, dark, 3.5)
    skill = ensure_contrast(_resolve_color(p, spec['skill'], accent), surface, dark, 3.5)

    contrast = int(spec['contrast'])
    if not (0 <= contrast <= 100):
        raise ValueError(f'contrast out of range: {contrast}')

    payload = {
        'codeThemeId': code_theme_id,
        'theme': {
            'accent': accent,
            'accentSource': 'custom',
            'contrast': contrast,
            'fonts': {'code': None, 'ui': None},
            'ink': ink,
            'opaqueWindows': True,
            'semanticColors': {
                'diffAdded': diff_added,
                'diffRemoved': diff_removed,
                'skill': skill,
            },
            'surface': surface,
        },
        'variant': variant,
    }
    validate_payload(payload)
    return payload


def validate_payload(payload):
    assert payload['variant'] in ('light', 'dark')
    cid = payload['codeThemeId']
    assert cid in VALID_CODE_THEMES and payload['variant'] in VALID_CODE_THEMES[cid], f'bad codeThemeId {cid}'
    t = payload['theme']
    for k in ('accent', 'ink', 'surface'):
        assert HEX_RE.match(t[k]), f'bad hex {k}={t[k]}'
    for k in ('diffAdded', 'diffRemoved', 'skill'):
        assert HEX_RE.match(t['semanticColors'][k]), f'bad hex semanticColors.{k}'
    assert isinstance(t['contrast'], int) and 0 <= t['contrast'] <= 100
    assert isinstance(t['opaqueWindows'], bool)
    assert 'code' in t['fonts'] and 'ui' in t['fonts']
    assert contrast_ratio(t['ink'], t['surface']) >= 4.5, 'ink contrast < 4.5'
    assert contrast_ratio(t['accent'], t['surface']) >= 3.0, 'accent contrast < 3.0'


def share_string(payload):
    return SHARE_PREFIX + json.dumps(payload, separators=(',', ':'), sort_keys=True)


def build_all():
    all_palettes = _all_palettes()
    result = {}
    for tid in THEME_ORDER:
        light = build_variant(tid, 'light', all_palettes)
        dark = build_variant(tid, 'dark', all_palettes)
        result[tid] = {
            'id': tid,
            'name': THEME_LABELS[tid],
            'light': light,
            'dark': dark,
            'share': {
                'light': share_string(light),
                'dark': share_string(dark),
            },
        }
    return result


def export_all(out_dir):
    os.makedirs(out_dir, exist_ok=True)
    themes = build_all()
    json_path = os.path.join(out_dir, 'codex-themes.json')
    with open(json_path, 'w', encoding='utf8') as f:
        json.dump(themes, f, ensure_ascii=False, indent=2)
        f.write('\n')

    txt_path = os.path.join(out_dir, 'codex-share-strings.txt')
    lines = [
        '# Y2K Agent Themes — Codex Desktop 分享串（codex-theme-v1）',
        '# 打开 Codex Desktop → 设置 → 外观 → 导入主题（Import theme），粘贴对应浅色或深色分享串。',
        '',
    ]
    for tid in THEME_ORDER:
        item = themes[tid]
        lines.append(f'## {item["name"]} ({tid})')
        lines.append(f'light: {item["share"]["light"]}')
        lines.append(f'dark:  {item["share"]["dark"]}')
        lines.append('')
    with open(txt_path, 'w', encoding='utf8') as f:
        f.write('\n'.join(lines))
    return json_path, txt_path, themes


# ───────── 外科手术式 TOML 更新（保留注释、格式、其他配置段与用户原有字体） ─────────

SECTION_HDR_RE = re.compile(r'^\s*(\[{1,2})([^\[\]\n]+)(\]{1,2})\s*(?:#.*)?$')
CHROME_SECTIONS = {
    'desktop.appearanceLightChromeTheme',
    'desktop.appearanceLightChromeTheme.fonts',
    'desktop.appearanceLightChromeTheme.semanticColors',
    'desktop.appearanceDarkChromeTheme',
    'desktop.appearanceDarkChromeTheme.fonts',
    'desktop.appearanceDarkChromeTheme.semanticColors',
}


def default_config_path():
    base = os.environ.get('CODEX_HOME', '').strip() or os.path.join(os.path.expanduser('~'), '.codex')
    return os.path.join(base, 'config.toml')


def _parse_sections(text):
    """把 TOML 按顶级 header 切分成 (header_name_or_None, lines) 列表，完整保留原样文本。"""
    sections = []
    cur_name = None
    cur_lines = []
    for line in text.splitlines(keepends=True):
        m = SECTION_HDR_RE.match(line)
        if m:
            sections.append((cur_name, cur_lines))
            cur_name = m.group(2).strip()
            cur_lines = [line]
        else:
            cur_lines.append(line)
    sections.append((cur_name, cur_lines))
    return sections


def _set_kv_in_section(lines, updates):
    """在指定 section 行列表里原地更新或追加 key = value。"""
    remaining = dict(updates)
    out = []
    for line in lines:
        replaced = False
        for k in list(remaining):
            if re.match(rf'^\s*{re.escape(k)}\s*=', line):
                out.append(f'{k} = {remaining.pop(k)}\n')
                replaced = True
                break
        if not replaced:
            out.append(line)
    if remaining:
        # 插在尾部空行之前
        trailing_blank = []
        while out and out[-1].strip() == '':
            trailing_blank.insert(0, out.pop())
        if out and not out[-1].endswith('\n'):
            out[-1] += '\n'
        for k, v in remaining.items():
            out.append(f'{k} = {v}\n')
        out.extend(trailing_blank)
    return out


def _remove_keys_in_section(lines, keys):
    out = []
    for line in lines:
        if any(re.match(rf'^\s*{re.escape(k)}\s*=', line) for k in keys):
            continue
        out.append(line)
    return out


def _format_chrome_blocks(variant_key, payload, preserved_fonts_lines=None):
    t = payload['theme']
    sc = t['semanticColors']
    bool_str = 'true' if t['opaqueWindows'] else 'false'
    blocks = [
        f'[{variant_key}]\n'
        f'accent = "{t["accent"]}"\n'
        f'accentSource = "custom"\n'
        f'contrast = {t["contrast"]}\n'
        f'ink = "{t["ink"]}"\n'
        f'opaqueWindows = {bool_str}\n'
        f'surface = "{t["surface"]}"\n\n'
    ]
    if preserved_fonts_lines:
        chunk = ''.join(preserved_fonts_lines)
        if not chunk.endswith('\n'):
            chunk += '\n'
        if not chunk.endswith('\n\n'):
            chunk += '\n'
        blocks.append(chunk)
    else:
        blocks.append(f'[{variant_key}.fonts]\n\n')
    blocks.append(
        f'[{variant_key}.semanticColors]\n'
        f'diffAdded = "{sc["diffAdded"]}"\n'
        f'diffRemoved = "{sc["diffRemoved"]}"\n'
        f'skill = "{sc["skill"]}"\n\n'
    )
    return ''.join(blocks)


def _atomic_write(path, content):
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    if tomllib is not None:
        tomllib.loads(content)  # 写入前强制校验 TOML 合法性
    fd, tmp = tempfile.mkstemp(prefix='.config.toml.y2k.', dir=os.path.dirname(os.path.abspath(path)))
    try:
        with os.fdopen(fd, 'w', encoding='utf8') as f:
            f.write(content)
        if os.path.exists(path):
            shutil.copymode(path, tmp)
        os.replace(tmp, path)
    except Exception:
        if os.path.exists(tmp):
            os.unlink(tmp)
        raise


def apply_to_config(theme_id, config_path=None, appearance=None):
    config_path = config_path or default_config_path()
    all_palettes = _all_palettes()
    light = build_variant(theme_id, 'light', all_palettes)
    dark = build_variant(theme_id, 'dark', all_palettes)

    if os.path.exists(config_path):
        backup_path = config_path + '.y2k-backup'
        if not os.path.exists(backup_path):
            shutil.copy2(config_path, backup_path)
        raw = open(config_path, encoding='utf8').read()
    else:
        raw = ''

    sections = _parse_sections(raw)
    preserved_light_fonts = None
    preserved_dark_fonts = None
    for name, lines in sections:
        if name == 'desktop.appearanceLightChromeTheme.fonts':
            preserved_light_fonts = lines
        elif name == 'desktop.appearanceDarkChromeTheme.fonts':
            preserved_dark_fonts = lines

    desktop_updates = {
        'appearanceLightCodeThemeId': f'"{light["codeThemeId"]}"',
        'appearanceDarkCodeThemeId': f'"{dark["codeThemeId"]}"',
    }
    if appearance in ('light', 'dark', 'system'):
        desktop_updates['appearanceTheme'] = f'"{appearance}"'

    chrome_text = (
        _format_chrome_blocks('desktop.appearanceLightChromeTheme', light, preserved_light_fonts)
        + _format_chrome_blocks('desktop.appearanceDarkChromeTheme', dark, preserved_dark_fonts)
    )

    new_parts = []
    saw_desktop = False
    inserted_chrome = False
    for name, lines in sections:
        if name in CHROME_SECTIONS:
            continue
        if name == 'desktop':
            saw_desktop = True
            updated = _set_kv_in_section(lines, desktop_updates)
            chunk = ''.join(updated)
            if not chunk.endswith('\n'):
                chunk += '\n'
            if not chunk.endswith('\n\n'):
                chunk += '\n'
            new_parts.append(chunk)
            new_parts.append(chrome_text)
            inserted_chrome = True
        else:
            new_parts.append(''.join(lines))

    if not saw_desktop:
        prefix = ''.join(new_parts)
        if prefix and not prefix.endswith('\n'):
            prefix += '\n'
        if prefix and not prefix.endswith('\n\n'):
            prefix += '\n'
        desktop_lines = ['[desktop]\n'] + [f'{k} = {v}\n' for k, v in desktop_updates.items()] + ['\n']
        result = prefix + ''.join(desktop_lines) + chrome_text
    else:
        assert inserted_chrome
        result = ''.join(new_parts)

    _atomic_write(config_path, result)
    return config_path, light, dark


def uninstall_from_config(config_path=None):
    config_path = config_path or default_config_path()
    if not os.path.exists(config_path):
        return False, config_path
    raw = open(config_path, encoding='utf8').read()
    sections = _parse_sections(raw)
    removed = False
    new_parts = []
    for name, lines in sections:
        if name in CHROME_SECTIONS:
            removed = True
            continue
        if name == 'desktop':
            cleaned = _remove_keys_in_section(
                lines,
                ('appearanceLightCodeThemeId', 'appearanceDarkCodeThemeId'),
            )
            if len(cleaned) != len(lines):
                removed = True
            new_parts.append(''.join(cleaned))
        else:
            new_parts.append(''.join(lines))
    if not removed:
        return False, config_path
    _atomic_write(config_path, ''.join(new_parts))
    return True, config_path


def build_settings_patch(theme_id, appearance=None, all_palettes=None):
    """生成可直接传给 Codex Desktop `write_settings` 工具的完整设置字典。"""
    if all_palettes is None:
        all_palettes = _all_palettes()
    light = build_variant(theme_id, 'light', all_palettes)
    dark = build_variant(theme_id, 'dark', all_palettes)
    patch = {
        'appearanceLightCodeThemeId': light['codeThemeId'],
        'appearanceDarkCodeThemeId': dark['codeThemeId'],
        'appearanceLightChromeTheme': light['theme'],
        'appearanceDarkChromeTheme': dark['theme'],
    }
    if appearance in ('light', 'dark', 'system'):
        patch['appearanceTheme'] = appearance
    return patch, light, dark


def is_codex_desktop_running():
    """检测本机是否正在运行 Codex Desktop GUI（运行中修改 config.toml 不会热加载且会被覆盖）。"""
    if sys.platform != 'darwin':
        return False
    try:
        r = subprocess.run(
            ['pgrep', '-f', '/Applications/ChatGPT.app/Contents/MacOS/ChatGPT'],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            check=False,
        )
        return r.returncode == 0
    except OSError:
        return False


def main(argv=None):
    ap = argparse.ArgumentParser(description='Y2K Agent Themes — Codex Desktop 配色版导出与安装器')
    ap.add_argument('--theme', default='qq2006-classic', choices=THEME_ORDER, help='要应用或导出的主题 ID（默认 qq2006-classic）')
    ap.add_argument('--appearance', choices=('light', 'dark', 'system'), help='同时切换 Codex 外观模式')
    ap.add_argument('--apply', action='store_true', help='写入 Codex Desktop config.toml（Codex 未运行时）')
    ap.add_argument('--force', action='store_true', help='即使检测到 Codex Desktop 正在运行也强制写入 config.toml')
    ap.add_argument('--json', action='store_true', help='输出可直接传给 Codex Desktop write_settings 工具的 JSON')
    ap.add_argument('--share', action='store_true', help='仅输出 codex-theme-v1 分享串，不修改本地配置')
    ap.add_argument('--export', action='store_true', help='导出全部 9 套到 --out 目录')
    ap.add_argument('--out', default='dist/codex', help='导出目录（默认 dist/codex）')
    ap.add_argument('--config', help='自定义 config.toml 路径（默认 $CODEX_HOME/config.toml 或 ~/.codex/config.toml）')
    ap.add_argument('--uninstall', action='store_true', help='从 Codex Desktop config.toml 移除 Y2K 配色')
    ap.add_argument('--list', action='store_true', help='列出全部 9 套主题 ID 与名称')
    a = ap.parse_args(argv)

    if a.list:
        for tid in THEME_ORDER:
            print(f'{tid:20s}  {THEME_LABELS[tid]}')
        return

    if a.uninstall:
        if not a.config and not a.force and is_codex_desktop_running():
            sys.exit(
                '检测到 Codex Desktop 正在运行：运行中修改 ~/.codex/config.toml 不会生效且会被覆盖。\n'
                '请先彻底退出 Codex Desktop（Cmd+Q）后再执行 --uninstall，或在 Codex 设置 → 外观中切换回默认主题。'
            )
        changed, path = uninstall_from_config(a.config)
        if changed:
            print(f'已从 {path} 移除 Codex Desktop 主题配色，重新打开 Codex Desktop 即可恢复默认主题。')
            if os.path.exists(path + '.y2k-backup'):
                print(f'首次安装前的原配置备份位于：{path}.y2k-backup')
        else:
            print(f'{path} 中未找到可移除的 Codex 主题配色。')
        return

    if a.export:
        json_path, txt_path, themes = export_all(a.out)
        print(f'已导出 {len(themes)} 套 Codex Desktop 配色主题（浅/深双色）：')
        print(f'  JSON:   {json_path}')
        print(f'  分享串: {txt_path}')
        return

    if a.json:
        patch, _, _ = build_settings_patch(a.theme, a.appearance)
        print(json.dumps(patch, ensure_ascii=False, indent=2))
        return

    if a.share:
        light = build_variant(a.theme, 'light')
        dark = build_variant(a.theme, 'dark')
        print(f'# {THEME_LABELS[a.theme]} ({a.theme}) — Codex Desktop 分享串')
        print('# 在 Codex Desktop → 设置 → 外观 → 导入主题（Import theme）粘贴对应串：')
        print(f'light: {share_string(light)}')
        print(f'dark:  {share_string(dark)}')
        return

    if a.apply:
        if not a.config and not a.force and is_codex_desktop_running():
            light = build_variant(a.theme, 'light')
            dark = build_variant(a.theme, 'dark')
            print('检测到 Codex Desktop 正在运行：直接写 ~/.codex/config.toml 不会热加载且会被覆盖，已跳过写文件。', file=sys.stderr)
            print('请改用以下任一方式立刻生效：', file=sys.stderr)
            print('  1) 在 Codex Desktop 内运行时：用 --json 生成配置并调用 write_settings 工具实时生效；', file=sys.stderr)
            print('  2) 手动免重启导入：打开 Codex Desktop → 设置 → 外观 → 导入主题，粘贴分享串：', file=sys.stderr)
            print(f'     深色: {share_string(dark)}', file=sys.stderr)
            print(f'     浅色: {share_string(light)}', file=sys.stderr)
            print('  3) 或先彻底退出 Codex Desktop（Cmd+Q）后重跑本命令。', file=sys.stderr)
            sys.exit(2)
        path, light, dark = apply_to_config(a.theme, a.config, a.appearance)
        print(f'已将「{THEME_LABELS[a.theme]}」({a.theme}) 写入 {path}')
        print(f'  浅色: surface={light["theme"]["surface"]} accent={light["theme"]["accent"]} code={light["codeThemeId"]}')
        print(f'  深色: surface={dark["theme"]["surface"]} accent={dark["theme"]["accent"]} code={dark["codeThemeId"]}')
        print('重新打开 Codex Desktop 即可看到新配色。')
        return

    ap.print_help()


if __name__ == '__main__':
    main()
