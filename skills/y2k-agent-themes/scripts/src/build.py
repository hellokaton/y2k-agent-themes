#!/usr/bin/env python3
"""T3 Code 复古主题生成器：一副骨架 CSS（skeleton.css）+ 多套色板（palettes.py）+ 一张共享雪碧图（sprite.py）。
用法：一般不直接调用，由仓库根目录的 install.py 先下载素材再调用 main()。
      python3 src/build.py [--out DIR] [--me 昵称]   构建 9 套主题到 DIR（默认 dist/）
依赖：Pillow；素材在 .cache/upstream/（install.py 按 assets.lock.json 下载）。"""
import json, os, re, shutil, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); ROOT = os.path.dirname(HERE)
import sprite, emo
from palettes import *            # noqa  各套色板与 THEMES
import palettes_v2                 # 第二阶段新增的色板与 THEMES_V2
import palettes_zangai as PZ       # 葬爱红 / 葬爱粉（值取自它们现网的变量块）
import palettes_concepts as PC     # 概念稿三套：qqfarm / qqpet / qq2008-sky
OUT = os.path.join(ROOT, 'dist')
NICK = '涐'          # 发布默认昵称；install.py --me 可换成自己的

ALL_THEMES = dict(THEMES); ALL_THEMES.update(palettes_v2.THEMES_V2)
ALL_THEMES.update({'qq2007-zangai-goth': dict(name=PZ.NAME_GOTH, dark=PZ.GOTH_DARK, light=PZ.GOTH_LIGHT, star=False),
                   'qq2008-zangai-pink': dict(name=PZ.NAME_PINK, dark=PZ.PINK_DARK, light=PZ.PINK_LIGHT, star=False)})
ALL_THEMES.update(PC.CONCEPTS); CONCEPTS = tuple(PC.CONCEPTS)
ZANGAI = ('qq2007-zangai-goth', 'qq2008-zangai-pink')   # 另一位代理维护 zangai/<id>.extra.css；他把专属部分搬完前，默认构建不写这两个文件
for _x in ('cs16-steam', 'winxp-luna'): ALL_THEMES.pop(_x, None)   # 用户已决定移除，归档在 archive/，不再构建

# ───────── 骨架默认值（QQ 三套的效果）：新变量见 SPEC-2 §5.1 ─────────
DEFAULTS = {
 'radius': '3px', 'row-radius': '2px', 'group-radius': '2px', 'menu-radius': '2px', 'dialog-radius': '3px', 'av-radius': '3px',
 'bw': '1px', 'raise': 'inset 0 1px 0 rgba(255,255,255,.5)', 'sunken': 'none', 'press': 'inset 0 1px 2px rgba(0,0,0,.35)',
 'group-raise': 'none', 'sel-hi': 'inset 0 1px 0 rgba(255,255,255,.55)', 'title-hi': 'inset 0 1px 0 rgba(255,255,255,.35)',
 'pop': '2px 2px 0 rgba(0,0,0,.28)',
 'font': 'Tahoma,"PingFang SC","Microsoft YaHei",sans-serif', 'title-font': 'Tahoma,"PingFang SC","Microsoft YaHei",sans-serif', 'body-font': 'var(--q-font)', 'body-size': '13px', 'box-radius': '0px', 'btnrow': '0px', 'send-right': '6px', 'send-bottom': '6px', 'send-h': '24px', 'body-pb': '32px', 'infobar-display': 'none', 'infobar-text': '""', 'infobar-bg': 'none', 'infobar-border': 'transparent', 'infobar-fg': 'inherit',
 'title-shadow': '0 1px 0 rgba(0,0,0,.35)', 'ui-size': '13px', 'strip-h': '28px', 'sb': '12px',
 'link': '#0000ee', 'focus-style': '1px solid var(--q-focus)', 'placeholder': 'var(--q-muted)', 'stop': '#a40000', 'check': 'currentColor',
 'toast-title': '"系统消息"', 'btn-hover-filter': 'brightness(1.1)', 'row-hover-fg': 'inherit', 'av-filter': 'none',
 'composer-inset': '42px', 'btn-hover-shadow': 'var(--q-raise)', 'btn-active-bg': 'var(--q-btn-bg)', 'glow': 'none', 'dash': 'solid', 'group-prefix': '""', 'bold': '600',
}
# lucide 图标名 -> 角色（只有该主题提供了这个角色才会替换）
LUCIDE_MAP = {
 'chevron-down': 'open', 'chevron-up': 'open', 'chevron-right': 'close', 'chevron-left': 'close',
 'search': 'search', 'paperclip': 'attach', 'mic': 'mic',
 'refresh-cw': 'refresh', 'star': 'star', 'package': 'group', 'book-open': 'group', 'shopping-bag': 'group', 'folder': 'group',
 'laptop': 'device', 'settings': 'settings', 'circle-check': 'ok', 'circle-dashed': 'busy',
}
ICON_ROLES = ['open', 'close', 'search', 'attach', 'mic', 'back', 'fwd', 'refresh', 'star', 'group', 'device', 'settings', 'ok', 'busy', 'qq'] + [f'av{i}' for i in range(1, 9)]

STAR = ("radial-gradient(1px 1px at 12% 18%,rgba(255,200,240,.10),transparent),"
        "radial-gradient(1px 1px at 47% 63%,rgba(200,220,255,.09),transparent),"
        "radial-gradient(1.5px 1.5px at 78% 31%,rgba(255,180,230,.08),transparent),"
        "radial-gradient(1px 1px at 91% 84%,rgba(255,230,250,.08),transparent)")
STAR_SIZE = "340px 260px,260px 310px,420px 300px,380px 340px"

def hexes(s): return re.findall(r'#[0-9a-fA-F]{3,6}\b', s)
def h6(c):
    c = c.lstrip('#')
    if len(c) == 3: c = ''.join(x*2 for x in c)
    return '#' + c.lower()
def first(s): return h6(hexes(s)[0])
def last(s): return h6(hexes(s)[-1])
def lum(c):
    c = h6(c)[1:]; r, g, b = (int(c[i:i+2], 16) for i in (0, 2, 4)); return (0.299*r + 0.587*g + 0.114*b)/255

def roles(p, dark):
    g = lambda k: p[k]
    acc = h6(g('acc'))
    fg_on = lambda c: '#0c1220' if lum(c) > 0.55 else '#ffffff'
    pb = first(g('btn-primary-bg')); pbl = last(g('btn-primary-bg'))
    return dict(
        canvas=h6(g('paper')), chrome=h6(g('frame')), toolbar=h6(g('tbmid')), toolbarForeground=h6(g('title-fg')),
        toolbarBorder=h6(g('title-border')), toolbarControl=first(g('btn-bg')), toolbarControlForeground=h6(g('btn-fg')),
        toolbarControlHover=last(g('btn-bg')),
        surface=h6(g('side-bg')), surfaceRaised=first(g('group-bg')), surfaceOverlay=h6(g('menu-bg')),
        text=h6(g('text')), textMuted=h6(g('muted')), border=h6(g('paper-border')), input=h6(g('input-border')),
        focus=h6(g('focus')), accent=acc, accentForeground=fg_on(acc),
        secondary=last(g('btn-bg')), secondaryForeground=h6(g('btn-fg')), muted=h6(g('track')), mutedForeground=h6(g('muted')),
        placeholder=h6(g('muted')), secondaryLabel=h6(g('muted')), iconMuted=h6(g('icon')),
        error='#f4728a' if dark else '#c8283c', errorForeground='#ffffff', errorSurface='#331721' if dark else '#fde8ea',
        warning='#e6be6a' if dark else '#a8700a', warningForeground='#fef3c7' if dark else '#ffffff', warningSurface='#332817' if dark else '#fff4d6',
        update=h6(g('peer')), updateForeground='#e0f2fe' if dark else '#ffffff', updateSurface=h6(g('row-hover-bg')),
        accentSurface=h6(g('selection-bg')), accentSurfaceForeground=h6(g('selection-fg')),
        messageSurface=h6(g('paper')), messageForeground=h6(g('text')),
        messageAction=pb, messageActionForeground=h6(g('btn-primary-fg')), messageActionHover=pbl,
        codeBackground=h6(g('code-bg')), codeForeground=h6(g('text')),
        searchMatchBackground=h6(g('selection-bg')), searchMatchForeground=h6(g('selection-fg')),
        searchMatchActiveBackground=acc, searchMatchActiveForeground=fg_on(acc),
        sidebar=h6(g('side-bg')), sidebarForeground=h6(g('text')), sidebarMutedForeground=h6(g('muted')),
        sidebarControlSurface=first(g('strip-bg')), sidebarRowHover=h6(g('row-hover-bg')),
        sidebarRowActive=first(g('sel-bg')), sidebarRowSelected=first(g('sel-bg')), sidebarBorder=h6(g('side-border')),
        terminalBackground=h6(g('code-bg')), terminalForeground=h6(g('text')), terminalCursor=h6(g('icon')),
        terminalSelection=h6(g('selection-bg')), terminalScrollbar=h6(g('thumb-border')), terminalScrollbarHover=h6(g('icon')),
    )

import base64, io, urllib.parse
from PIL import Image
def _title_img():
    b = io.BytesIO(); Image.open(sprite.A('img_im_IMBorderTop.png')).convert('RGBA').crop((25, 0, 26, 26)).save(b, 'PNG', optimize=True)
    return 'url("data:image/png;base64,' + base64.b64encode(b.getvalue()).decode() + '")'
TITLE_IMG = _title_img()
# 所有主题：悬停提示统一浅黄底黑字
for _id, _T in ALL_THEMES.items():
    if _id in ZANGAI or _id in CONCEPTS: continue
    for _m in ('dark', 'light'):
        _T[_m].update({'tip-bg': '#ffffe1', 'tip-fg': '#000000', 'tip-border': '#000000'})
# 对比度清单（>=4.5）：link / inline code / 表头 / 引用文字 对各自底色；不足则把前景向白（深色）或黑（浅色）拉到达标
def _rgb(c): c = h6(c)[1:]; return [int(c[i:i+2], 16) for i in (0, 2, 4)]
def _L(c):
    f = lambda v: (v/255/12.92) if v/255 <= .03928 else (((v/255)+.055)/1.055)**2.4
    r, g, b = map(f, _rgb(c)); return .2126*r + .7152*g + .0722*b
def contrast(a, b):
    x, y = sorted((_L(a), _L(b)), reverse=True); return (x+.05)/(y+.05)
def fix_fg(fg, bg, dark):
    t = (255, 255, 255) if dark else (0, 0, 0); c = _rgb(fg)
    for i in range(21):
        h = '#%02x%02x%02x' % tuple(round(v + (tv - v)*i/20) for v, tv in zip(c, t))
        if contrast(h, bg) >= 4.5: return h
    return h
LINK_DARK = {'qq-qzone-zangai': '#8cb8ff'}
for _id, _T in ALL_THEMES.items():
    for _m in ('dark', 'light'):
        _p = _T[_m]; _dk = _m == 'dark'; _paper = h6(_p['paper'])
        if _dk and _id in LINK_DARK: _p['link'] = LINK_DARK[_id]
        _p['link'] = fix_fg(_p.get('link', '#0000ee'), _paper, _dk)
        _p['muted'] = fix_fg(_p['muted'], _paper, _dk)          # 引用块文字
        _p['text'] = fix_fg(_p['text'], h6(_p['code-bg']) if hexes(_p['code-bg']) else _paper, _dk)  # 行内代码 / 表头文字
        _chk = {'link': contrast(_p['link'], _paper), 'quote(muted)': contrast(_p['muted'], _paper), 'code(text/code-bg)': contrast(_p['text'], last(_p['code-bg']))}
        if os.environ.get('DEBUG'): print(f'contrast {_id}/{_m}', {k: round(v, 1) for k, v in _chk.items()})
        assert all(v >= 4.5 for v in _chk.values()), (_id, _m, _chk)

# ───────── 个人资料区（SPEC-6 §1）：两行结构，昵称行与签名行各自字号 / 颜色 ─────────
# id -> (用户昵称, 年代签名, 昵称色 light, 昵称色 dark, 昵称阴影)；发布构建昵称统一「我」，签名本身不含个人信息
PROF = {
 'qq2006-classic': ('ぃ網吧の @ME@ ゞ', '[包夜5塊，Token 無限]', '#0b2a78', 'var(--q-group-fg)', 'none'),
 'qq2007-hualun': ('灬夜貓孓の @ME@', '[通宵燒 Token，衹爲莪の夢]', '#0b2a78', 'var(--q-group-fg)', 'none'),
 'qq-qzone-zangai': ('ゞ葬愛の @ME@ 灬', '[伱の上丅文裏，從來沒囿莪]', 'var(--q-me)', 'var(--q-me)', 'var(--q-glow)'),
 'fzl-candy': ('★糖果の @ME@ ヤ', '[伱是莪寫過最甜の提示詞]', 'var(--q-me)', 'var(--q-me)', 'var(--q-glow)'),
 'qq2007-zangai-goth': ('ヾ葬愛·血瞳の @ME@', '[莪被 compact ㄋ，忘ㄋ伱]', 'var(--q-me)', 'var(--q-me)', 'var(--q-glow)'),
 'qq2008-zangai-pink': ('★葬愛....@ME@ ヤ', '[寫完 Skill 就忘記妳]', 'var(--q-me)', 'var(--q-me)', 'var(--q-glow)'),
 'qqfarm': ('灬偷菜の @ME@ ゞ', '[半夜3點，偷伱の額度]', 'var(--q-group-fg)', 'var(--q-group-fg)', 'none'),
 'qqpet': ('灬企鵝の主人 @ME@', '[Agent 餓ㄋ，該喂提示詞ㄋ]', 'var(--q-group-fg)', 'var(--q-group-fg)', 'none'),
 'qq2008-sky': ('ゞ藍天の @ME@ 灬', '[莪の上丅文裏，衹囿伱]', 'var(--q-group-fg)', 'var(--q-group-fg)', 'none'),
}
for _id, _nick in ((i, p[0]) for i, p in PROF.items() if i in ALL_THEMES):   # 聊天里「我」的名字 = 资料区昵称，所有主题一致
    for _m in ('dark', 'light'): ALL_THEMES[_id][_m]['me-name'] = f'"{_nick}"'
PROF_DEFAULT = PROF['qq2006-classic']
# 资料区头像按主题挑（found/qqimage2008 经典系统头像，用户 2026-12-04：不同主题头像不能一样，要符合主题）
PROF_AV = {'qq2006-classic': 'boy_18',      # QQ 帽少年：网吧包夜
           'qq2007-hualun': 'boy_09',       # 眼镜紫发：通宵写码
           'qq2008-sky': 'misc_03',         # 冲浪企鹅：蓝天
           'qq-qzone-zangai': 'boy_29',     # 紫发遮眼：空间葬爱
           'fzl-candy': 'girl_02',          # 粉色双马尾：糖果
           'qq2007-zangai-goth': 'boy_13',  # 红墨镜：血瞳
           'qq2008-zangai-pink': 'girl_18', # 粉发星星：葬爱粉
           'qqfarm': 'animal_18',           # 奶牛：农场
           'qqpet': 'misc_01'}              # 围巾企鹅：QQ 宠物
def _av(name):
    f = os.path.join(sprite.CACHE, 'prof', f'av-{name}.webp')
    if not os.path.exists(f):
        Image.open(sprite.Q(f'{name}.png')).convert('RGB').resize((96, 96), Image.LANCZOS).save(f, 'WEBP', quality=75, method=6)   # 350 -> 96 只缩小；显示 48px（q75 放大 2 倍目测与 q86 无差，每张省约 900 字符）
    return _b64('image/webp', open(f, 'rb').read())
PUBLIC = True         # 开源版只有发布构建：昵称用 NICK，检查不含个人信息
SCOPE = ['qq2006-classic', 'qq2007-hualun', 'qq-qzone-zangai', 'fzl-candy', *CONCEPTS]
def _pil_png(im, n):
    import io
    b = io.BytesIO(); im.quantize(n, method=2, dither=0).save(b, 'PNG', optimize=True); return b.getvalue()
def _b64(mime, data): return f'url("data:{mime};base64,' + base64.b64encode(data).decode() + '")'
def _prof_assets():
    """资料条四张小图；生成一次缓存在 .cache/build/prof/。"""
    d = os.path.join(sprite.CACHE, 'prof'); os.makedirs(d, exist_ok=True)
    mk = {'av.webp': None, 'st.png': None, 'st-busy.png': None, 'lv.png': None}
    if not all(os.path.exists(os.path.join(d, n)) for n in mk):
        f = sprite.F
        Image.open(sprite.Q('boy_02.png')).convert('RGB').resize((96, 96), Image.LANCZOS).save(os.path.join(d, 'av.webp'), 'WEBP', quality=86)   # 350 -> 96 只缩小；显示 48px
        for out, n in (('st.png', 'online.png'), ('st-busy.png', 'meeting.png')):    # 24px 原图，显示 12px（整 2 倍）
            open(os.path.join(d, out), 'wb').write(_pil_png(Image.open(f('iqq', n)).convert('RGBA'), 32))
        strip = Image.new('RGBA', (140, 32), (0, 0, 0, 0))    # 四个等级图标拼一条：32px 原图 + 4px 间隔，显示 16px + 2px
        for i, n in enumerate(('sun', 'moon', 'moon', 'star')): strip.paste(Image.open(f('mingqq', f'level_{n}.png')).convert('RGBA'), (i * 36, 0))
        open(os.path.join(d, 'lv.png'), 'wb').write(_pil_png(strip, 64))
    r = lambda n: open(os.path.join(d, n), 'rb').read()
    return {'prof-av': _b64('image/webp', r('av.webp')), 'prof-st': _b64('image/png', r('st.png')), 'prof-st-busy': _b64('image/png', r('st-busy.png')), 'prof-lv': _b64('image/png', r('lv.png'))}
PROF_VARS = _prof_assets()
for _id, _n in PROF_AV.items():
    if _id in ALL_THEMES:
        for _m in ('dark', 'light'): ALL_THEMES[_id][_m]['prof-av'] = _av(_n)

def _res(c, p):
    """昵称色可以是 #hex 或 var(--q-键)：解析成 hex 用于对比度检查"""
    m = re.match(r'var\(--q-([\w-]+)\)', c)
    return h6(first(p[m.group(1)])) if m else h6(c)

def nav_css(P):
    # 标题栏前进 / 后退：QQ 小工具条按钮 18x18（边框、底色跟主题），箭头用 CSS 三角
    arrows = []
    for nm, side in (('arrow-left', 'right'), ('arrow-right', 'left')):
        B = f'html [data-slot="sidebar-inner"] button:has(svg.lucide-{nm})'
        arrows.append(f'{B}{{width:18px!important;height:18px!important;min-width:18px!important;padding:0!important;position:relative;background:var(--q-btn-bg)!important;border:1px solid var(--q-btn-border)!important;border-radius:3px!important;color:var(--q-btn-fg)!important;box-shadow:none!important}}\n'
                      f'{B} svg{{display:none!important}}\n'
                      f'{B}::after{{content:"";position:absolute;left:50%;top:50%;margin:-4px 0 0 -3px;border:4px solid transparent;border-{side}-color:currentColor;border-{side}-width:5px}}\n'
                      f'{B}:hover{{background:var(--q-row-hover-bg)!important;border-color:var(--q-row-hover-border)!important}}\n'
                      f'{B}:is(:disabled,[aria-disabled="true"]){{color:var(--q-muted)!important;border-color:var(--q-muted)!important;opacity:1!important}}')
    return '\n'.join(arrows) + f'\n{P} :is([data-slot="badge"],[class*="badge"]){{background:var(--q-btn-bg)!important;border:1px solid var(--q-btn-border)!important;border-radius:3px!important;color:var(--q-btn-fg)!important}}'

def profile_css(fid, T):
    nm, sg, c_l, c_d, sh = PROF.get(fid, PROF_DEFAULT)
    if PUBLIC: nm = re.sub(r' ?@ME@ ?', NICK, nm)     # 「偷菜の 涐 ゞ」→「偷菜の涐ゞ」：汉字两边不留空格
    H = '[class*="h-[var(--workspace-topbar-height)]"]'; P = f'html [data-slot="sidebar-inner"] {H}'
    # 签名色：主题 muted，对资料条底色（渐变两端）不足 4.5 则向黑 / 白拉
    sig = {}; nk = {}
    for mode, c in (('light', c_l), ('dark', c_d)):
        p = T[mode]; dk = mode == 'dark'; bgs = [h6(x) for x in hexes(p['strip-bg'])]
        g = h6(p['muted'])
        for bg in bgs: g = fix_fg(g, bg, dk)
        nick = _res(c, p)
        for bg in bgs: nick = fix_fg(nick, bg, dk)       # 昵称色不足 4.5 时向黑 / 白拉到达标
        for bg in bgs: assert contrast(nick, bg) >= 4.5 and contrast(g, bg) >= 4.5, ('资料条对比度不足', fid, mode)
        sig[mode] = g; nk[mode] = nick
    # QQ2009 真截图的三行结构：头像框 56px（环 1px + 间隙 3px + 头像 48px）在左；右侧第 1 行状态图标 + 昵称，第 2 行签名独占整行，第 3 行等级图标
    # 行高 22 / 18 / 16 = 56，与头像框上下对齐；条内左 8px、上下 6px；状态图标左缘 = 第一个等级图标左缘 = 72px
    bg1 = ','.join(['var(--q-prof-lv) 72px 46px/70px 16px no-repeat', 'var(--q-prof-st-img) 72px 11px/12px 12px no-repeat', 'var(--q-prof-av) 12px 10px/48px 48px no-repeat',
                    'linear-gradient(var(--q-paper),var(--q-paper)) 9px 7px/54px 54px no-repeat',
                    'linear-gradient(var(--q-group-fg),var(--q-group-fg)) 8px 6px/56px 56px no-repeat', 'var(--q-strip-bg)'])
    box = 'position:absolute;left:0;right:0;box-sizing:border-box;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;pointer-events:none'
    out = (f'{P}{{position:relative;margin-bottom:68px!important;overflow:visible!important}}\n'
           f'html [data-slot="sidebar-inner"]{{--q-prof-st-img:var(--q-prof-st);--q-prof-sign-now:var(--q-prof-sign);--q-prof-name:"{nm}";--q-prof-sign:"{sg}"}}\n'
           'html [data-slot="sidebar-inner"]:has(:is([aria-label*=", Working"],[aria-label*=", Connecting"])){--q-prof-st-img:var(--q-prof-st-busy);--q-prof-sign-now:"[忙碌中]"}\n'
           f'{P}::before{{content:var(--q-prof-name);top:100%;height:68px;z-index:3;padding:6px 4px 0 88px;line-height:22px;font-size:14px;font-weight:400;{box};'
           f'color:{nk['light']};text-shadow:{sh};background:{bg1};border-bottom:1px solid var(--q-strip-border)}}\n'
           f'{P}::after{{content:var(--q-prof-sign-now);top:calc(100% + 28px);height:18px;z-index:4;padding:0 4px 0 72px;line-height:18px;font-size:13px;font-weight:400;{box};'
           f'color:{sig["light"]}}}\n'
           f'html.dark [data-slot="sidebar-inner"] {H}::before{{color:{nk['dark']}}}\n'
           f'html.dark [data-slot="sidebar-inner"] {H}::after{{color:{sig["dark"]}}}\n')
    return out + nav_css(P)

# ───────── 雪碧图：所有主题共享一张图 ─────────
ITEMS = sprite.all_items()
SPRITE_PNG = os.path.join(sprite.CACHE, 'sprite.png')
POS, SIZE = sprite.build(ITEMS, SPRITE_PNG)

def icon_vars(icons):
    icons = {r: n for r, n in icons.items() if n in POS}
    return {f'i-{r}': sprite.css_of(POS, SIZE, n) for r, n in icons.items()}

def icon_rules(icons):
    icons = {r: n for r, n in icons.items() if n in POS}
    g = {}
    for name, role in LUCIDE_MAP.items():        # 同一角色的多个 lucide 名合成一条规则；color:transparent 等共用声明在 qq_icons_css 里统一给一次
        if role in icons: g.setdefault(role, []).append(f'svg.lucide-{name}')
    return '\n'.join(f'{",".join(sels)}{{width:{POS[icons[role]][2]/2:g}px!important;height:{POS[icons[role]][3]/2:g}px!important;background:var(--q-i-{role})!important}}' for role, sels in g.items())


# ───────── 现代线性图标清零（SPEC-6 §3）：优先年代位图；没有位图的功能按钮 = QQ 小工具条按钮 + 12px 块状遮罩小图标 ─────────
# lucide 名 -> 雪碧图名（只给 SCOPE 四套；整数倍 2 倍最近邻，显示尺寸 = 原图 / 2）
SP_MAP = {'square-pen': 'friend', 'settings': 'msgmode', 'git-pull-request-arrow': 'attach', 'circle-dot': 'info', 'chart-no-axes-column': 'myhome',
          'laptop': 'game', 'laptop-minimal': 'game', 'plus': 'pm_plus', 'git-branch': 'chat', 'git-commit-horizontal': 'mail', 'file-diff': 'icon'}
# 12x12 网格、全是整数矩形的块状小图标（用作遮罩，颜色取按钮文字色）
_R = lambda *r: ''.join(f'M{x} {y}h{w}v{h}H{x}z' for x, y, w, h in r)
_FR = [(0, 1, 12, 1), (0, 10, 12, 1), (0, 2, 1, 8), (11, 2, 1, 8)]          # 外框 12x10
MASKS = {
 'rgt': _R(*_FR, (8, 2, 2, 8)), 'bot': _R(*_FR, (1, 7, 10, 3)), 'lft': _R(*_FR, (2, 2, 2, 8)),
 'det': _R(*_FR, (3, 3, 6, 1), (3, 5, 6, 1), (3, 7, 6, 1)),
 'max': _R((0, 0, 5, 1), (0, 1, 1, 4), (7, 0, 5, 1), (11, 1, 1, 4), (0, 11, 5, 1), (0, 7, 1, 4), (7, 11, 5, 1), (11, 7, 1, 4)),
 'copy': _R((0, 3, 8, 1), (0, 10, 8, 1), (0, 4, 1, 6), (7, 4, 1, 6), (3, 0, 9, 1), (11, 1, 1, 7), (8, 7, 3, 1), (3, 1, 1, 2)),
 'wrap': _R((0, 1, 12, 1), (0, 5, 9, 1), (9, 5, 1, 4), (5, 8, 4, 1), (3, 7, 1, 3), (4, 6, 1, 1), (4, 10, 1, 1), (0, 10, 2, 1)),
 'fork': _R((1, 0, 3, 3), (8, 0, 3, 3), (4, 9, 3, 3), (2, 3, 1, 2), (9, 3, 1, 2), (2, 5, 8, 1), (5, 6, 1, 3)),
 'clock': _R((2, 0, 8, 1), (2, 11, 8, 1), (0, 2, 1, 8), (11, 2, 1, 8), (1, 1, 1, 1), (10, 1, 1, 1), (1, 10, 1, 1), (10, 10, 1, 1), (5, 3, 1, 4), (6, 6, 3, 1)),
 'check': _R((1, 5, 2, 2), (3, 7, 2, 2), (5, 5, 2, 2), (7, 3, 2, 2), (9, 1, 2, 2)),
 'reply': 'M0 4l4-4v8zM4 3h7v7H9V5H4z', 'dots': _R((0, 5, 2, 2), (5, 5, 2, 2), (10, 5, 2, 2)),
}
MASK_OF = {'maximize-2': 'max', 'square-menu': 'det', 'panel-bottom': 'bot', 'panel-right': 'rgt', 'panel-left-close': 'lft', 'panel-left': 'lft',
           'text-wrap': 'wrap', 'copy': 'copy', 'git-fork': 'fork', 'reply': 'reply', 'ellipsis': 'dots', 'clock': 'clock', 'check': 'check'}
MASK_X = {k: 12 * i for i, k in enumerate(MASKS)}      # 12 个遮罩拼成一条 144x12 的雪碧，按 mask-position 取格（省 11 份 svg 头）
MASK_VARS = {'ms': 'url("data:image/svg+xml,%3Csvg xmlns=\'http://www.w3.org/2000/svg\' viewBox=\'0 0 ' + str(12 * len(MASKS)) + ' 12\'%3E' + ''.join(f'%3Cpath transform=\'translate({MASK_X[k]})\' d=\'{v}\'/%3E' for k, v in MASKS.items()) + '%3C/svg%3E")'}
def qq_icons_css():
    out = []
    g = {}
    for name, sp in SP_MAP.items(): g.setdefault(sp, []).append(f'svg.lucide-{name}')
    for sp, sels in g.items():
        w, h = POS[sp][2:]
        out.append(f'{",".join(sels)}{{width:{w/2:g}px!important;height:{h/2:g}px!important;background:{sprite.css_of(POS, SIZE, sp)}!important}}')
    ico = [f'svg.lucide-{n}' for n, r in LUCIDE_MAP.items() if QQ_ICONS.get(r) in POS] + [f'svg.lucide-{n}' for n in SP_MAP]
    out.append(f'{",".join(ico)}{{color:transparent!important;flex:none;image-rendering:pixelated}}')      # 位图图标：线条色透明即不可见，不再逐条隐藏子元素
    # VS Code 品牌图标（不是 lucide）也换成位图
    w, h = POS['quick'][2:]
    out.append(f'[data-thread-details-block-id="openIn"] svg:not([class*="lucide"]){{width:{w/2:g}px;height:{h/2:g}px;background:{sprite.css_of(POS, SIZE, "quick")};flex:none;image-rendering:pixelated}}[data-thread-details-block-id="openIn"] svg:not([class*="lucide"])>*{{display:none}}')
    all_ = ','.join(f'svg.lucide-{n}' for n in MASK_OF)
    out.append(f'{all_}{{width:12px!important;height:12px!important;margin:0!important;flex:none;color:inherit;background:currentColor!important;stroke:none!important;mask-image:var(--q-ms);mask-size:{12 * len(MASKS)}px 12px;mask-repeat:no-repeat}}')
    for n, m in MASK_OF.items(): out.append(f'svg.lucide-{n}{{mask-position:-{MASK_X[m]}px 0}}svg.lucide-{n}>*{{visibility:hidden}}')
    btn = ','.join(f'svg.lucide-{n}' for n in MASK_OF if n not in ('ellipsis', 'clock', 'check'))
    B = f'html :is(button,[data-slot="toggle"]):has(>:is({btn}))'
    out.append(f'{B}{{display:inline-flex!important;align-items:center;justify-content:center;width:18px!important;height:18px!important;min-width:18px!important;min-height:18px!important;padding:0!important;'
               'background:var(--q-tb,var(--q-btn-bg))!important;border:1px solid var(--q-tbb,var(--q-btn-border))!important;border-radius:3px!important;color:var(--q-tbf,var(--q-btn-fg))!important;box-shadow:none!important}')
    # 悬停 / 按下只改变量（上面的按钮规则读取），不再重复那一长串图标选择器
    out.append('html :is(button,[data-slot="toggle"]):hover{--q-tb:var(--q-row-hover-bg);--q-tbb:var(--q-row-hover-border)}')
    out.append('html :is(button,[data-slot="toggle"]):is([aria-pressed="true"],[data-pressed]){--q-tb:var(--q-sel-bg);--q-tbb:var(--q-sel-border);--q-tbf:var(--q-sel-fg)}')
    out.append('html [data-chat-composer-footer] svg.lucide-ellipsis{color:var(--q-strip-fg)}')
    return '\n'.join(out)

def vars_block(p, icons):
    q = dict(DEFAULTS)
    p = dict(p)
    if p.get('title-img'): p['title-bg'] = f'{TITLE_IMG} left top/100% 100% no-repeat,' + p.pop('title-img')
    q.update({k: v for k, v in p.items() if k not in ('extra', 'icons', 'star')})
    star = p.get('star', False)
    q['paper-deco'] = STAR if star else q.get('paper-deco', 'none')
    q['paper-deco-size'] = STAR_SIZE if star else q.get('paper-deco-size', 'auto')
    return q

SCROLL_QQ = ('::-webkit-scrollbar{width:var(--q-sb);height:var(--q-sb)}::-webkit-scrollbar-track{background:var(--q-track)}'
             '::-webkit-scrollbar-thumb{background:var(--q-thumb)!important;border:var(--q-bw) solid var(--q-thumb-border)!important;border-radius:var(--q-radius)!important;box-shadow:var(--q-raise)!important}')
def skeleton_css(icons, extra='', scroll=SCROLL_QQ):
    s = open(os.path.join(HERE, 'skeleton.css'), encoding='utf8').read().replace('@SCROLL@', scroll)
    s = s.replace('@ICONS@', icon_rules(icons)).replace('@PROFILE@', '')
    wh = lambda n: POS[icons[n] if icons.get(n) in POS else 'qq']
    s = re.sub(r'@w\((\w+)\)', lambda m: f'{wh(m.group(1))[2]/2:g}', s)
    s = re.sub(r'@h\((\w+)\)', lambda m: f'{wh(m.group(1))[3]/2:g}', s)
    return s + '\n' + extra

# T3 的 aria-label 随界面语言变（client-settings.language）。源码里只写一种语言，构建时自动补另一种（对照取自 T3 自带语言包）
LANG_PAIRS = [('Working', '工作中'), ('Connecting', '正在连接'), ('Approval', '待批准'), ('Input', '待输入'), ('Request', '待响应'),
              ('Waiting', '等待中'), ('Failed', '失败'), ('Limited', '受限'), ('Done', '完成'), ('Woke', '已唤醒'),
              ('Attach files or a folder', '添加文件或文件夹'), ('Start voice input', '开始语音输入'),
              ('Toggle thread details panel', '切换会话详情面板'), ('Toggle terminal drawer', '切换终端抽屉'), ('Toggle right panel', '切换右侧面板')]
_OTHER = {a: b for a, b in LANG_PAIRS} | {b: a for a, b in LANG_PAIRS}
def bilingual(css):
    """[aria-label*=", Working"] -> 同时认「工作中」。在选择器列表里直接并列，在复合选择器里包 :is()。"""
    def rep(m):
        op, pre, word = m.group(1), m.group(2), m.group(3)
        if word not in _OTHER: return m.group(0)
        alt = f'[aria-label{op}"{pre or ""}{_OTHER[word]}"]'
        before, after = css[m.start() - 1], css[m.end():m.end() + 1]
        return f'{m.group(0)},{alt}' if before in '(,' and after in ',)' else f':is({m.group(0)},{alt})'
    css = re.sub(r'\[aria-label(\*?=)"(, )?([^"]+)"\]', rep, css)
    return re.sub(r':has\(:is\(([^()]*)\)\)', r':has(\1)', css)        # :has(:is(a,b)) 等于 :has(a,b)

KEEP_VARS = ('prof-name', 'prof-sign')     # 发布后让人一行改昵称 / 签名：这两个变量名不压缩
LIMIT = 50000
def minify(css):
    """去空白 + 把 --q-xxx 自定义属性压成 --qN（字符串里的内容原样保留）。"""
    css = re.sub(r'(\[[\w-]+[~|^$*]?=)"([A-Za-z_][\w-]*)"\]', r'\1\2]', css)      # [attr="ident"] -> [attr=ident]：省引号（含逗号 / 空格 / 中文的值不动）
    parts = re.split(r'("(?:[^"]|\n)*?")', css)      # 奇数项是字符串字面量
    names = {}
    def ren(m):
        k = m.group(1)
        if k in KEEP_VARS: return m.group(0)
        if k not in names:
            n = len(names); d = ''
            while True:
                d = '0123456789abcdefghijklmnopqrstuvwxyz'[n % 36] + d; n = n // 36 - 1
                if n < 0: break
            names[k] = 'q' + d
        return '--' + names[k]
    out = []
    for i, t in enumerate(parts):
        if i % 2 == 0:
            t = re.sub(r'--q-([\w-]+)', ren, t)
            t = re.sub(r'\s+', ' ', t)
            t = re.sub(r' ?([{};,>]) ?', r'\1', t)
            t = re.sub(r':\s+', ':', t)
            t = re.sub(r'(?<![\d.\w])0\.(\d)', r'.\1', t)
            t = t.replace(';}', '}')
        out.append(t)
    return ''.join(out).strip()

def check(fid, css):
    assert '\\' not in css, 'T3 会丢弃含反斜杠的规则'
    assert '℡' not in css, '℡ 在默认字体里渲染成小号 TEL，像乱码（CORE.md 昵称规则）'
    assert all(m.startswith('data:') or m == 'x' for m in re.findall(r'url\(\s*["\']?([^"\')]+)', css)), 'non-data url'
    if PUBLIC:
        for bad in ('@ME@', '@PET@', '/Users/', 'C:\\Users'): assert bad.lower() not in css.lower(), (fid, '发布构建含个人信息', bad)

def make(dark_p, light_p, name, star, icons=None, extra='', scroll=SCROLL_QQ):
    icons = icons or QQ_ICONS
    dp = dict(dark_p); lp = dict(light_p)
    if star: dp['star'] = lp['star'] = True
    if PUBLIC:
        for p in (dp, lp):
            for k, v in p.items():
                if isinstance(v, str): p[k] = v.replace('@ME@', urllib.parse.quote(NICK)) if 'data:' in v else re.sub(r' ?@ME@ ?', NICK, v)   # data: SVG 里要百分号编码
    vd, vl = vars_block(dp, icons), vars_block(lp, icons)
    com = {k: v for k, v in vd.items() if vl.get(k) == v}           # 深浅相同的变量只写一次，放 :root
    decl = lambda d: ''.join(f'--q-{k}:{v};' for k, v in d.items())
    css = (':root{' + decl({**PROF_VARS, **icon_vars(icons), **MASK_VARS, **com}) + '}\n.dark{' + decl({k: v for k, v in vd.items() if k not in com}) + '}\n:root:not(.dark){' + decl({k: v for k, v in vl.items() if k not in com}) + '}\n' + skeleton_css(icons, extra, scroll))
    css = re.sub(r'/\*.*?\*/', '', css, flags=re.S)
    css = bilingual(minify(css))
    dr = roles(dark_p, True); lr = roles(light_p, False)
    return dict(version=1, name=name, appearance='dark', canvas=dr['canvas'], accent=dr['accent'], colors=dr, variants={'light': lr}, css=css)

QQ_ICONS = {r: r for r in ICON_ROLES if r in POS}
QQ_ICONS.pop('device', None)   # 笔记本图标没有对应位图，走兜底

# 主题列表里显示的名字：和对话、宣传页用同一套叫法，避免歧义（用户 2026-12-04）
NAMES = {'qq2006-classic': 'QQ2006 经典', 'qq2007-hualun': 'QQ2007 华伦', 'qq2008-sky': 'QQ2008 天空蓝',
         'qq-qzone-zangai': 'QQ空间 葬爱', 'fzl-candy': '非主流 糖果', 'qq2007-zangai-goth': '葬爱红',
         'qq2008-zangai-pink': '葬爱粉', 'qqfarm': 'QQ农场', 'qqpet': 'QQ宠物'}
# 聊天里 AI 的名字：全中文、贴主题（用户 2026-12-04：展示不要中英混合）；葬爱系沿用各自色板里的火星文名
PEERS = {'qq2006-classic': '网管', 'qq2007-hualun': '夜班小助手', 'qq2008-sky': '云朵助手', 'fzl-candy': '泡泡糖助手',
         'qqfarm': '农场管家', 'qqpet': '小企鹅'}
def build_one(fid, T):
    T = {**T, 'name': NAMES.get(fid, T['name'])}
    if fid in PEERS: T = {**T, **{m: {**T[m], 'peer-name': f'"{PEERS[fid]}"'} for m in ('dark', 'light')}}
    extra = T.get('extra', '') + '\n' + profile_css(fid, T) + '\n' + qq_icons_css() + '\n' + emo.emo_css(POS, SIZE)
    for d in ('zangai', 'extra'):                                  # 主题专属样式：zangai/<id>.extra.css 或 extra/<id>.extra.css，接在骨架之后，照样过反斜杠 / 体积 / 对比度检查
        hook = os.path.join(HERE, d, fid + '.extra.css')
        if os.path.exists(hook): extra += '\n' + open(hook, encoding='utf8').read()
    if '@PET@' in extra: extra = extra.replace('@PET@', pet_strip())
    if PUBLIC: extra = re.sub(r'data:image/svg\+xml,[^")]*', lambda m: m.group(0).replace('@ME@', urllib.parse.quote(NICK)), extra); extra = re.sub(r' ?@ME@ ?', NICK, extra)   # 装饰 SVG 里的昵称也换成「涐」
    icons = dict(T.get('icons', QQ_ICONS)); icons.update({f'av{i}': 'a_' + n for i, n in enumerate(sprite.THREAD_AV.get(fid, []), 1)})   # 每套主题自己的 8 个线程行头像
    return make(T['dark'], T['light'], T['name'], T.get('star', False), icons, extra, T.get('scroll', SCROLL_QQ))

def pet_strip():
    """QQ宠物托盘企鹅 16x16：打工 + 3 帧常态竖排（extra/qqpet.extra.css 的 @PET@）"""
    strip = Image.new('RGBA', (16, 64), (0, 0, 0, 0))
    for i, n in enumerate(('work', 'normal', 'normal', 'normal')): strip.paste(Image.open(sprite.F('qqpet-tray', f'GG_{n}_1.png')).convert('RGBA'), (0, 16 * i))
    b = io.BytesIO(); strip.save(b, 'PNG', optimize=True); return base64.b64encode(b.getvalue()).decode()

def main(argv):
    global NICK
    out = argv[argv.index('--out') + 1] if '--out' in argv else OUT
    if '--me' in argv: NICK = argv[argv.index('--me') + 1]
    os.makedirs(out, exist_ok=True)
    for fid in SCOPE + list(ZANGAI):
        obj = build_one(fid, ALL_THEMES[fid]); check(fid, obj['css']); n = len(obj['css'])
        with open(os.path.join(out, fid + '.json'), 'w', encoding='utf8') as f: json.dump(obj, f, ensure_ascii=False)
        shutil.copyfile(SPRITE_PNG, os.path.join(out, fid + '.png'))
        print(f'{fid:20s} {n:6d} chars css' + ('' if n <= LIMIT else f'   WARNING: 超过 {LIMIT}，稳定版 T3 会拒绝'))

if __name__ == '__main__':
    main(sys.argv[1:])
