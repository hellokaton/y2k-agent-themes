"""状态表情 CSS（emo.css 模板 + 雪碧图坐标）。build.py 在 qq_icons_css() 之后拼接。"""
import os, re
HERE = os.path.dirname(os.path.abspath(__file__))
def emo_css(pos, size):
    s = open(os.path.join(HERE, 'emo.css'), encoding='utf8').read()
    n = lambda v: f'{-v/2:g}px'
    s = re.sub(r'@X\((\w+)\)', lambda m: n(pos[m.group(1)][0]), s)
    s = re.sub(r'@Y\((\w+)\)', lambda m: n(pos[m.group(1)][1]), s)
    s = re.sub(r'@P\((\w+)\)', lambda m: f'{n(pos[m.group(1)][0])} {n(pos[m.group(1)][1])}', s)
    return s.replace('@Z', f'{size[0]/2:g}px {size[1]/2:g}px')
