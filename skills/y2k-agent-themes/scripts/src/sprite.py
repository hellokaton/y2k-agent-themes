"""雪碧图生成：把各套素材放大到 2x 后拼成一张 PNG（themes/<id>.png 共用）。依赖 Pillow。
放大一律整数倍最近邻；高清大图（algo='down'）只允许 lanczos 缩小，禁止放大。
SPRITE[name] = (x, y, w, h)，单位为 2x 像素；CSS 里用 css_of() 取 background 简写。"""
import os
from PIL import Image, ImageSequence

HERE = os.path.dirname(os.path.abspath(__file__))
_CACHE_ROOT = os.environ.get('Y2K_THEMES_CACHE_ROOT', '').strip() or os.path.join(
    os.environ.get('XDG_CACHE_HOME', '').strip() or os.path.join(os.path.expanduser('~'), '.cache'),
    'y2k-agent-themes',
)
UP = os.environ.get('Y2K_THEMES_CACHE', '').strip() or os.path.join(_CACHE_ROOT, 'upstream')  # install.py 按 assets.lock.json 下载的原图
CACHE = os.path.join(_CACHE_ROOT, 'build'); os.makedirs(CACHE, exist_ok=True)
A = lambda n: os.path.join(UP, 'assets', n)
H = lambda n: os.path.join(UP, 'assets-hi', n)
X = lambda n: os.path.join(UP, 'assets-x', n)
F = lambda *p: os.path.join(UP, 'found', *p)
Q = lambda n: F('qqimage2008', n.replace('.png', '.jpg'))   # QQ2008 经典头像（350px）
# 线程行头像：每套主题自己的 8 个（QQ2008 经典系统头像 350px 原图），雪碧图里放全部，CSS 只把本主题的 8 个映射成 av1..av8
THREAD_AV = {
 'qq2006-classic': 'boy_02 boy_13 boy_07 girl_04 boy_21 girl_17 boy_12 animal_09',
 'qq2007-hualun': 'boy_22 boy_05 boy_08 girl_11 boy_10 girl_15 boy_23 girl_21',
 'qq2008-sky': 'animal_31 animal_22 animal_28 animal_14 animal_20 girl_23 boy_06 animal_35',
 'qq-qzone-zangai': 'girl_01 girl_03 girl_07 boy_14 girl_19 boy_25 girl_26 boy_26',
 'fzl-candy': 'girl_14 girl_20 animal_01 animal_29 animal_36 girl_10 animal_06 girl_25',
 'qq2007-zangai-goth': 'boy_19 boy_17 girl_08 boy_20 boy_24 girl_13 boy_16 girl_12',
 'qq2008-zangai-pink': 'girl_09 girl_24 girl_22 girl_16 girl_05 girl_06 animal_08 boy_03',
 'qqfarm': 'animal_37 animal_05 animal_25 animal_19 animal_02 animal_03 animal_27 animal_10',
 'qqpet': 'misc_02 animal_04 animal_15 animal_13 animal_21 animal_24 animal_32 animal_30',
}
THREAD_AV = {k: v.split() for k, v in THREAD_AV.items()}
SHEET_W = 704   # 疑问表情 14 帧横条 = 14*48 = 672，要放得下一整行

def probe(p): return Image.open(p).size

def render(src, h2, algo='nn'):
    """小图：整数倍最近邻放大。高清大图（algo='down'）：只允许 lanczos 缩小，禁止放大。"""
    im = src if isinstance(src, Image.Image) else Image.open(src).convert('RGBA')
    w, h = im.size
    if algo == 'down':
        assert h2 <= h, ('不许放大', src, h, h2)
        return im.resize((round(h2 * w / (h * 2)) * 2, h2), Image.LANCZOS)   # 宽取偶数（与旧版 ffmpeg scale=-2 一致，雪碧图坐标不变）
    assert h2 % h == 0, (src, h, h2)
    return im.resize((w * h2 // h, h2), Image.NEAREST)

def build(items, out_png):
    """items: [(name, src, h2, algo)] -> 写 out_png，返回 {name:(x,y,w,h)} 与整图尺寸"""
    cells = [(name, render(src, h2, algo)) for name, src, h2, algo in items]
    x = y = rowh = 0; pos = {}   # 货架式排布，留 2px 间隔防渗色
    for name, im in cells:
        w, h = im.size
        if x + w > SHEET_W: x = 0; y += rowh + 2; rowh = 0
        pos[name] = (x, y, w, h); x += w + 2; rowh = max(rowh, h)
    sheet = Image.new('RGBA', (SHEET_W, y + rowh), (0, 0, 0, 0))
    for name, im in cells: sheet.alpha_composite(im, pos[name][:2])
    sheet.save(out_png, optimize=True)
    return pos, sheet.size

# ───────── 素材清单：name -> (源, 高度 2x px, 算法) ─────────
def qq_items():
    it = []
    hi = lambda i: H(f'hualun_a{i}.png')
    # 头像：前 6 张用 96px 高清源缩到 64，后 2 张用原版 40px xbr 放大
    # 头像见文件末尾 all_items()：THREAD_AV 里的全部头像，lanczos 缩小到 80（显示 40 CSS px）
    it.append(('qq', H('hualun_qqbar_logo.png'), 40, 'down'))
    ic = lambda n, f, s=None: it.append((n, f, 2 * probe(f)[1], 'nn'))   # 原图整数倍(2x)最近邻放大，CSS 里 image-rendering:pixelated
    ic('open', A('img_group_open.png')); ic('close', A('img_group_close.png'))
    ic('search', A('img_SearchButton.png')); ic('msg', A('img_MsgManagerButton.png'))
    ic('attach', A('img_im_IMBigToolbarSendFile.png')); ic('mic', A('img_im_IMSmallToolbarPtt.png'))
    ic('pic', A('img_im_IMSmallToolbarPicture.png')); ic('font', A('img_im_IMSmallToolbarFont.png'))
    for n, f in [('back', 'QZoneDlgBack'), ('fwd', 'QZoneDlgForward'), ('refresh', 'QZoneDlgRefresh'), ('star', 'QZoneDlgFavorites'),
                 ('home', 'QZoneDlgHomePage'), ('info', 'QZoneDlgInfo'), ('myhome', 'QZoneDlgMyHome'), ('friend', 'SessionDlgFriend'),
                 ('msgmode', 'SessionDlgMsgMode'), ('gmanage', 'groupmanage')]:
        ic(n, X(f + '.png'))
    for n, f in [('mail', 'MailButton'), ('game', 'GameButton'), ('chat', 'ChatRoomButton'), ('qqhome', 'QQHome'), ('quick', 'IMSmallToolbarQuick'),
                 ('love', 'Send_Love'), ('icon', 'icon'), ('group', 'IMSmallToolbarGroup')]:
        ic(n, X(f + '.png'))
    return it

# SPEC-7 §2 状态表情：found/qqface-bin20060407/<n>.gif（24x24），name -> (gif 号, 帧数, 总时长秒, 放大倍数)。帧横向拼成一条（steps() 动画要求帧之间无空隙）
# 放大倍数 2：显示 24 CSS px；4：大微笑显示 48 CSS px。整数倍最近邻，显示 = 雪碧像素 / 2（视网膜 1:1）
EMO = {'e_type': (38, 3, .8, 2), 'e_sweat': (27, 7, 1.28, 2), 'e_cry': (9, 6, .9, 2), 'e_ask': (32, 14, 2.8, 2), 'e_win': (82, 2, .4, 2), 'e_smile': (0, 4, 3.1, 4)}
SVC = {'sv_member': 'QQMember', 'sv_vip': 'QQVIP'}      # lumaqq/Images 的 16x16 年代服务图标
def emo_strip(num, n):
    frames = [f.convert('RGBA') for f in ImageSequence.Iterator(Image.open(F('qqface-bin20060407', f'{num}.gif')))][:n]
    strip = Image.new('RGBA', (24 * n, 24), (0, 0, 0, 0))
    for i, f in enumerate(frames): strip.paste(f, (24 * i, 0))
    return strip
def emo_items():
    it = [(k, emo_strip(g, n), 24 * z, 'nn') for k, (g, n, d, z) in EMO.items()]
    for k, f in SVC.items(): it.append((k, F('lumaqq', 'Images', f + '.gif'), 32, 'nn'))
    return it

def css_of(pos, size, name):
    x, y, w, h = pos[name]; W, H_ = size
    return f'var(--theme-background-image) -{x/2:g}px -{y/2:g}px/{W/2:g}px {H_/2:g}px no-repeat'

def all_items():
    it = qq_items()
    G = lambda n: os.path.join(HERE, 'assets-gen', n + '.png')
    for n in ('pm_plus', 'pm_minus', 'xp_up', 'xp_down', 'cs_down', 'cs_right'):
        it.append((n, G(n), 32, 'nn'))
        it.append(('chat', X('ChatRoomButton.png'), 2 * probe(X('ChatRoomButton.png'))[1], 'nn'))   # ponytail: 历史上缩进进了循环，保留以免移动雪碧图坐标（win98 / winxp / cs16 的 css 还引用它）
    it += emo_items()
    for n in dict.fromkeys(n for v in THREAD_AV.values() for n in v): it.append(('a_' + n, Q(n + '.png'), 80, 'down'))   # 放最后：不挪动其它图标坐标
    return it
