"""非主流 · 糖果的色板与图标映射。"""
from palettes import P
ROLES = ['open','close','search','attach','mic','back','fwd','refresh','star','group','ok','busy','qq']+[f'av{i}' for i in range(1,9)]
def icons(**over):
    d = {r: r for r in ROLES}; d['qq'] = 'chat'; d.update(over); return d

# ───────── 非主流·糖果 / 伤感 ─────────
CAN_C = dict(radius='4px', row_radius='3px', group_radius='4px', menu_radius='3px', dialog_radius='4px', av_radius='4px', bold='700')
CANDY_LIGHT = P(
 title_bg='linear-gradient(180deg,#ff9fcc 0%,#ff6fb3 49%,#f55aa5 51%,#ff85c0 100%)', title_fg='#ffffff', title_border='#e0408f', frame='#ffb6d9', paper='#fff5fa', paper_border='#ff9fcc', text='#4a1530', muted='#a55a82', me='#ff3d9a', peer='#8a5cf5',
 side_bg='#ffe3f1', side_border='#ff9fcc', group_bg='linear-gradient(180deg,#fff0f8,#ffc4e1)', group_border='#ff9fcc', group_fg='#c2186b', row_hover_bg='#ffd1e8', row_hover_border='#ff9fcc',
 sel_bg='linear-gradient(180deg,#ffd9ec,#ffa9d3)', sel_border='#ff6fb3', sel_fg='#7a0a44', strip_bg='linear-gradient(180deg,#fff0f8,#ffd0e8)', strip_border='#ff9fcc', strip_fg='#c2186b',
 input_bg='#ffffff', input_border='#ff9fcc', btn_bg='linear-gradient(180deg,#ffffff,#ffd0e8)', btn_border='#ff6fb3', btn_fg='#7a0a44', btn_primary_bg='linear-gradient(180deg,#ff8cc4,#f0489a)', btn_primary_border='#c2186b', btn_primary_fg='#ffffff',
 menu_bg='#fff5fa', menu_border='#ff9fcc', menu_hl_bg='#ff6fb3', menu_hl_fg='#ffffff', tip_bg='#fff5fa', tip_fg='#7a0a44', tip_border='#ff6fb3',
 thumb='linear-gradient(90deg,#ffd0e8,#ff9fcc)', thumb_border='#ff6fb3', track='#ffe9f4', code_bg='#fff0f8', code_border='#ffb6d9', icon='#e0408f', focus='#ff6fb3', avatar_ring='#ff9fcc',
 selection_bg='#ffb6d9', selection_fg='#5a0a35', me_name='"╭ァ糖菓菋の@ME@"', peer_name='"o○泡沫AI○o"', strip_label='"ღ 伱若安好·便媞晴兲 ღ"', glow='0 0 6px rgba(255,255,255,.6)', dash='solid', tbmid='#d02a82', acc='#ff3d9a', group_prefix='"ღ "',
 paper_deco='radial-gradient(circle,rgba(255,130,190,.22) 2px,transparent 2.6px)', paper_deco_size='26px 26px', **CAN_C)
CANDY_DARK = P(
 title_bg='linear-gradient(180deg,#3a3a3e 0%,#1f1f22 49%,#141416 51%,#232326 100%)', title_fg='#e8e8ea', title_border='#000000', frame='#1a1a1c', paper='#0f0f10', paper_border='#3a3a3e', text='#d0d0d2', muted='#8a8a90', me='#e0455e', peer='#9aa7b8',
 side_bg='#141416', side_border='#2a2a2e', group_bg='linear-gradient(180deg,#34343a,#202024)', group_border='#4a4a50', group_fg='#e0455e', row_hover_bg='#232326', row_hover_border='#3a3a3e',
 sel_bg='linear-gradient(180deg,#5a1626,#3c0f19)', sel_border='#c21f3a', sel_fg='#ffd0d6', strip_bg='linear-gradient(180deg,#2a2a2e,#1c1c1f)', strip_border='#3a3a3e', strip_fg='#c0a0a6',
 input_bg='#141416', input_border='#4a4a50', btn_bg='linear-gradient(180deg,#3a3a3e,#232326)', btn_border='#5a5a60', btn_fg='#e0e0e2', btn_primary_bg='linear-gradient(180deg,#d62d48,#9a1428)', btn_primary_border='#e0455e', btn_primary_fg='#ffffff',
 menu_bg='#1c1c1f', menu_border='#4a4a50', menu_hl_bg='#a8182f', menu_hl_fg='#ffffff', tip_bg='#2a1a1e', tip_fg='#ffd0d6', tip_border='#c21f3a',
 thumb='linear-gradient(90deg,#34343a,#4a4a50)', thumb_border='#5a5a60', track='#141416', code_bg='#0a0a0b', code_border='#2a2a2e', icon='#e0455e', focus='#e0455e', avatar_ring='#5a5a60',
 selection_bg='#7a1426', selection_fg='#ffffff', me_name='"〆、殇@ME@╰"', peer_name='"ヤ墨染·AI〃"', strip_label='"〜 莪們説ぬ鍀永遠，卟過④說説而已 〜"', glow='0 0 5px rgba(194,31,58,.35)', dash='solid', tbmid='#1f1f22', acc='#c21f3a', group_prefix='"† "',
 av_filter='grayscale(1)', **CAN_C)

THEMES_V2 = {
 'fzl-candy': dict(name='非主流 · 糖果甜心 / 伤感黑红', dark=CANDY_DARK, light=CANDY_LIGHT, icons=icons(qq='qq')),
}

# 对比度修正（每对前景/背景 >= 4.5）
CANDY_LIGHT['stop'] = '#a40000'; CANDY_DARK['stop'] = '#ff9a9a'
CANDY_LIGHT['menu-hl-bg'] = '#c2186b'
