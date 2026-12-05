"""概念稿三套（用户 2026-12-04 拍板）：qqfarm / qqpet / qq2008-sky。
色值取自 concepts/<id>.html 的浅 / 深两套变量（农场、宠物取自真截图的木板 / 叶绿 / 骨头奶油色；天空蓝取自 found/woshipm-qq-history/qq2008.jpg，见 found/PALETTE.md A 节）。
mk() 把概念稿变量映射成骨架色板；专属样式在 extra/<id>.extra.css。"""

def mk(c, **kw):
    g0 = c.get('g0', c['panel'])
    d = {
     'title-bg': f"linear-gradient(180deg,{c['hd']},{c['hd2']})", 'title-fg': c['hdt'], 'title-border': c['wood'] if 'wood' in c else c['bd'],
     'title-hi': f"inset 0 1px 0 {c.get('hi', 'rgba(255,255,255,.35)')}",
     'frame': c['hd'], 'paper': c['panel'], 'paper-border': c['bd'], 'text': c['tx'], 'muted': c['mu'], 'me': c['me'], 'peer': c['ot'],
     'side-bg': c['side'], 'side-border': c['bd'],
     'group-bg': c['grp'], 'group-border': c['bd'], 'group-fg': c['grpt'],
     'row-hover-bg': c['panel2'], 'row-hover-border': c['bd'],
     'sel-bg': c['sel'], 'sel-border': c['bd'], 'sel-fg': c['selt'],
     'strip-bg': f"linear-gradient(180deg,{g0},{c['grp']})", 'strip-border': c['bd'], 'strip-fg': c['grpt'],
     'input-bg': c['inp'], 'input-border': c['bd'],
     'btn-bg': f"linear-gradient(180deg,{g0},{c['qbm']})", 'btn-border': c['qbd'], 'btn-fg': c['qbt'],
     'btn-primary-bg': c['pbg'], 'btn-primary-border': c['pbd'], 'btn-primary-fg': c['pfg'],
     'menu-bg': c['panel'], 'menu-border': c['bd'], 'menu-hl-bg': c['mhl'], 'menu-hl-fg': c['mhlt'],
     'tip-bg': c['tip'], 'tip-fg': c['tipt'], 'tip-border': c['tipbd'],
     'thumb': f"linear-gradient(90deg,{c['grp']},{c['qbm']})", 'thumb-border': c['bd'], 'track': c['panel2'],
     'code-bg': c['code'], 'code-border': c['bd'],
     'icon': c['ico'], 'focus': c['foc'], 'avatar-ring': c['bd'], 'selection-bg': c['selbg'], 'selection-fg': c['selfg'],
     'peer-name': '"T3 Agent"', 'strip-label': '""', 'glow': 'none', 'dash': 'solid', 'tbmid': c['hd2'], 'acc': c['ac'],
     'link': c['link'], 'stop': c['stop'], 'bold': '700', 'send-right': '0px', 'send-bottom': '4px', 'send-h': '22px', 'btnrow': '28px', 'body-pb': '0px',
     'box-radius': '2px', 'radius': '3px', 'infobar-display': 'block', 'infobar-bg': c['tip'], 'infobar-border': c['tipbd'], 'infobar-fg': c['tipt'],
    }
    d.update({f'st-{k}': v for k, v in zip('wnfd', c['st'])}); d['vip'] = c['vip']
    d.update(kw)
    return d

# ───────── QQ农场·偷菜 2009：木牌 + 黑土 + 叶绿 ─────────
FARM_L = dict(st=('#1d6a3a','#9a4a00','#8a1c1c','#5e4a33'), vip='#8a2b12', hd='#946030', hd2='#7f5226', hdt='#fff6d8', wood='#6b4423', side='#fff8e1', grp='#c9e08a', grpt='#27400e', panel='#fff8e1', panel2='#f6ebc8', bd='#6b4423',
              tx='#2b1d0e', mu='#5e4a33', ac='#8a3b12', sel='#ffe9a8', selt='#2b1d0e', code='#f6ebc8', inp='#fffdf2', me='#1d6a3a', ot='#7a2a0a',
              tip='#fff1b8', tipbd='#b58900', tipt='#4a3200', qbm='#f2b25c', qbd='#7a4b12', qbt='#2b1700', g0='#fff8e1',
              pbg='linear-gradient(180deg,#ffe29a,#eba14a)', pbd='#7a4b12', pfg='#2b1700', mhl='#7f5226', mhlt='#fff6d8',
              ico='#7a4b12', foc='#eba14a', selbg='#ffe9a8', selfg='#2b1d0e', link='#0b5fa8', stop='#6a0000')
FARM_D = dict(st=('#8ee0a8','#ffc27a','#ffb4b4','#cdbb94'), vip='#ffb58a', hd='#4a301a', hd2='#3a2514', hdt='#ffefc8', wood='#2b1b0e', side='#1e1810', grp='#2b3a16', grpt='#ddefb5', panel='#1e1810', panel2='#2a2016', bd='#8a6238',
              tx='#f3e9d2', mu='#cdbb94', ac='#ffb58a', sel='#4a3b12', selt='#ffe9a8', code='#15100a', inp='#15100a', me='#8ee0a8', ot='#ffb58a',
              tip='#3a2f12', tipbd='#b58900', tipt='#ffe9a8', qbm='#6b4a1e', qbd='#c58b3a', qbt='#fff1cc', g0='#2a2016', hi='rgba(255,230,160,.25)',
              pbg='linear-gradient(180deg,#8a5a1c,#6b4510)', pbd='#ffd27a', pfg='#ffffff', mhl='#6b4a1e', mhlt='#fff1cc',
              ico='#e8c27a', foc='#eba14a', selbg='#6b4a1e', selfg='#fff1cc', link='#8ccbff', stop='#ffd0c8')
FARM_NAME = 'QQ农场·偷菜 2009 (浅/深)'

# ───────── QQ宠物·企鹅 2006：叶绿 + 骨头奶油色 ─────────
PET_L = dict(st=('#1d6a3a','#9a2a1e','#8a1c1c','#4a5a2a'), vip='#b02a1e', hd='#4d7424', hd2='#3f6a1e', hdt='#fdffe0', side='#fbfbd6', grp='#d6e8a0', grpt='#1f3a0a', panel='#ffffe9', panel2='#f4f6c8', bd='#527925',
             tx='#1a2a0a', mu='#4a5a2a', ac='#9a2a1e', sel='#ffee99', selt='#1a2a0a', code='#f4f6c8', inp='#fffff4', me='#1d6a3a', ot='#8a2a1e',
             tip='#fefed3', tipbd='#7a6a3a', tipt='#3a2f00', qbm='#cfe59a', qbd='#2f5a10', qbt='#12260a', g0='#ffffe9',
             pbg='linear-gradient(180deg,#e6f3b8,#a9cf5a)', pbd='#2f5a10', pfg='#12260a', mhl='#3f6a1e', mhlt='#fdffe0',
             ico='#3f6a1e', foc='#e0a020', selbg='#ffee99', selfg='#1a2a0a', link='#0b5fa8', stop='#8a0000')
PET_D = dict(st=('#8ee0a8','#ffb4a0','#ffb4b4','#b8c896'), vip='#ff9c8e', hd='#2f4a18', hd2='#243a12', hdt='#effad0', side='#111a0b', grp='#26391a', grpt='#ddefb5', panel='#0f1809', panel2='#18240f', bd='#527925',
             tx='#eef4dc', mu='#b8c896', ac='#ff9c8e', sel='#4a4412', selt='#fff4b0', code='#0b1206', inp='#0b1206', me='#8ee0a8', ot='#ffb4a0',
             tip='#2e2a12', tipbd='#b8a050', tipt='#fff0b0', qbm='#2f4a18', qbd='#7fa844', qbt='#ffffff', g0='#18240f', hi='rgba(200,255,120,.2)',
             pbg='linear-gradient(180deg,#4a7a22,#2f5014)', pbd='#a9d86a', pfg='#ffffff', mhl='#3f6a1e', mhlt='#ffffff',
             ico='#a9d86a', foc='#e0b040', selbg='#4a4412', selfg='#fff4b0', link='#8ccbff', stop='#ffb4b4')
PET_NAME = 'QQ宠物·企鹅 2006 (浅/深)'

# ───────── QQ2008 天空蓝：qq2008.jpg 实测天蓝 + 米黄选中行 ─────────
SKY_L = dict(st=('#a40000','#8a5a00','#4a5a66','#1d6a3a'), vip='#8e1b1b', hd='#89c5ea', hd2='#99dcf9', hdt='#0b2f4c', side='#fefefe', grp='#d2edfe', grpt='#0b2f4c', panel='#fefefe', panel2='#f2f8fd', bd='#6dc2fb',
             tx='#180e05', mu='#4a5a66', ac='#833e3e', sel='#fae9bb', selt='#180e05', code='#f2f8fd', inp='#ffffff', me='#1d6a3a', ot='#1a2a9a',
             tip='#fffbe6', tipbd='#e2c46d', tipt='#4a3a00', qbm='#9fd4ff', qbd='#00558e', qbt='#06263f', g0='#ffffff',
             pbg='linear-gradient(180deg,#ffffff,#74bbf1)', pbd='#00558e', pfg='#06263f', mhl='#1f6fb5', mhlt='#ffffff',
             ico='#1f6fb5', foc='#fcb833', selbg='#fae9bb', selfg='#180e05', link='#0b5fa8', stop='#a40000')
SKY_D = dict(st=('#ffb0a8','#ffd27a','#a9bccb','#8ee0a8'), vip='#ffb0a8', hd='#27506f', hd2='#1f4260', hdt='#eaf4fb', side='#101c27', grp='#1b3144', grpt='#dcebf6', panel='#0f1a24', panel2='#14232f', bd='#2f5b7c',
             tx='#e8eff5', mu='#a9bccb', ac='#ffb0a8', sel='#4a3f1a', selt='#fff2cc', code='#0b141c', inp='#0b141c', me='#8ee0a8', ot='#9cb6ff',
             tip='#3a3418', tipbd='#8a7430', tipt='#f2e2a8', qbm='#1b3144', qbd='#2f5b7c', qbt='#ffffff', g0='#14232f', hi='rgba(160,220,255,.25)',
             pbg='linear-gradient(180deg,#2f78b8,#245a85)', pbd='#8cccff', pfg='#ffffff', mhl='#2f6a99', mhlt='#ffffff',
             ico='#8cccff', foc='#d9a53a', selbg='#4a3f1a', selfg='#fff2cc', link='#8cccff', stop='#ffb4b4')
SKY_CLOUD = 'radial-gradient(circle,var(--q-cl) 65%,#0000 67%) 72% 14px/16px 16px no-repeat,radial-gradient(circle,var(--q-cl) 65%,#0000 67%) calc(72% + 11px) 8px/22px 22px no-repeat,radial-gradient(circle,var(--q-cl) 65%,#0000 67%) calc(72% + 26px) 15px/15px 15px no-repeat,radial-gradient(ellipse,var(--q-cl) 70%,#0000 72%) calc(72% + 3px) 20px/44px 12px no-repeat'
SKY_NAME = 'QQ2008 天空蓝 (浅/深)'

INFO = {'qqfarm': '"农场提示：作物成熟后请及时收获，枯萎的地块需要铲除重种。"',
        'qqpet': '"主人，我在这里等你回复，别让我饿肚子哦！"',
        'qq2008-sky': '"QQ 安全提示：交谈中请勿轻信汇款、中奖信息，谨防 Agent 删库跑路。"'}
def _sky(c, cl):
    return {'infobar-text': INFO['qq2008-sky'], 'cloud': SKY_CLOUD, 'cl': cl, 'title-bg': f"var(--q-cloud),linear-gradient(180deg,{c['hd']},{c['hd2']})"}
CONCEPTS = {
 'qqfarm': dict(name=FARM_NAME, dark=mk(FARM_D, **{'infobar-text': INFO['qqfarm']}), light=mk(FARM_L, **{'infobar-text': INFO['qqfarm']}), star=False),
 'qqpet': dict(name=PET_NAME, dark=mk(PET_D, **{'infobar-text': INFO['qqpet']}), light=mk(PET_L, **{'infobar-text': INFO['qqpet']}), star=False),
 'qq2008-sky': dict(name=SKY_NAME, dark=mk(SKY_D, **_sky(SKY_D, 'rgba(255,255,255,.07)')), light=mk(SKY_L, **_sky(SKY_L, 'rgba(255,255,255,.85)')), star=False),
}
