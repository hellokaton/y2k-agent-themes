"""纯标准库生成折叠箭头位图（2x，32×32），4x 超采样抗锯齿。输出到 assets-gen/。"""
import os, zlib, struct, math
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, 'assets-gen'); os.makedirs(OUT, exist_ok=True)
S = 4; N = 32
def png(path, px):  # px: N*N list of (r,g,b,a)
    raw = b''.join(b'\x00' + b''.join(bytes(px[y*N+x]) for x in range(N)) for y in range(N))
    def ch(t, d): return struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t+d) & 0xffffffff)
    open(path, 'wb').write(b'\x89PNG\r\n\x1a\n' + ch(b'IHDR', struct.pack('>IIBBBBB', N, N, 8, 6, 0, 0, 0)) + ch(b'IDAT', zlib.compress(raw, 9)) + ch(b'IEND', b''))
def hexc(h): h = h.lstrip('#'); return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))
def render(path, f):
    """f(x,y) 在 0..32 浮点坐标上返回 (r,g,b,a) 或 None；4x4 超采样"""
    out = []
    for y in range(N):
        for x in range(N):
            acc = [0, 0, 0, 0]
            for sy in range(S):
                for sx in range(S):
                    c = f(x + (sx+.5)/S, y + (sy+.5)/S)
                    if c: a = c[3]/255; acc[0] += c[0]*a; acc[1] += c[1]*a; acc[2] += c[2]*a; acc[3] += a
            n = S*S
            if acc[3] == 0: out.append((0, 0, 0, 0))
            else: out.append((round(acc[0]/acc[3]), round(acc[1]/acc[3]), round(acc[2]/acc[3]), round(255*acc[3]/n)))
    png(path, out)
def seg(px, py, ax, ay, bx, by):
    dx, dy = bx-ax, by-ay; t = max(0, min(1, ((px-ax)*dx + (py-ay)*dy)/(dx*dx+dy*dy))); return math.hypot(px-(ax+t*dx), py-(ay+t*dy))
def box(sign, fill='#ffffff', border='#808080', ink='#000000'):
    # 98 风格 + / - 小方框：13css = 26px，居中
    b = hexc(border); k = hexc(ink); w = hexc(fill)
    def f(x, y):
        if 3 <= x < 29 and 3 <= y < 29:
            if x < 5 or x >= 27 or y < 5 or y >= 27: return (*b, 255)
            if 9 <= x < 23 and 15 <= y < 17: return (*k, 255)
            if sign == '+' and 15 <= x < 17 and 9 <= y < 23: return (*k, 255)
            return (*w, 255)
    return f
def xpcircle(up):
    # XP 任务窗格的圆形箭头：白→浅蓝渐变圆 + 蓝色双 V
    ink = hexc('#215dc6'); ring = hexc('#ffffff')
    def f(x, y):
        d = math.hypot(x-16, y-16)
        if d > 14: return None
        if d > 12: return (*ring, 255)
        t = (y-4)/24; c = tuple(round(a + (b-a)*t) for a, b in zip(hexc('#ffffff'), hexc('#aebcec')))
        for off in (-4.2, 3.0):
            if up: A = (10.5, 15+off+4); M = (16, 15+off); B = (21.5, 15+off+4)
            else:  A = (10.5, 15+off); M = (16, 15+off+4); B = (21.5, 15+off)
            if min(seg(x, y, *A, *M), seg(x, y, *M, *B)) < 1.5: return (*ink, 255)
        return (*c, 255)
    return f
def tri(kind, color):
    ink = hexc(color)
    def inside(x, y, p):
        (x1, y1), (x2, y2), (x3, y3) = p
        d = (y2-y3)*(x1-x3) + (x3-x2)*(y1-y3); a = ((y2-y3)*(x-x3) + (x3-x2)*(y-y3))/d; b = ((y3-y1)*(x-x3) + (x1-x3)*(y-y3))/d
        return a >= 0 and b >= 0 and 1-a-b >= 0
    P = {'down': [(8, 11), (24, 11), (16, 21)], 'right': [(11, 8), (11, 24), (21, 16)]}[kind]
    return lambda x, y: (*ink, 255) if inside(x, y, P) else None
if __name__ == '__main__':
    j = lambda n: os.path.join(OUT, n + '.png')
    render(j('pm_plus'), box('+')); render(j('pm_minus'), box('-'))
    render(j('pm_plus_d'), box('+', '#1c1c1c', '#5a5a5a', '#d4d4d4')); render(j('pm_minus_d'), box('-', '#1c1c1c', '#5a5a5a', '#d4d4d4'))
    render(j('xp_up'), xpcircle(True)); render(j('xp_down'), xpcircle(False))
    render(j('cs_down'), tri('down', '#c4b550')); render(j('cs_right'), tri('right', '#c4b550'))
