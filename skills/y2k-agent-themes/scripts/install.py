#!/usr/bin/env python3
"""T3 Code 网吧怀旧主题：下载素材 → 本机构建 → 装进 T3 Code。

  python3 install.py                 安装全部 9 套
  python3 install.py --me 小明        把资料卡昵称里的「涐」换成你的名字
  python3 install.py --uninstall     删除本项目装的主题文件
  python3 install.py --build-only    只构建不安装（默认输出到缓存 dist/ 或 --out 目录）

素材（头像、表情、图标）不在仓库里：按 assets.lock.json 从公开仓库下载到本地缓存，
链接固定到 commit，逐个校验 sha256。依赖 Python 3.9+ 与 Pillow。
"""
import argparse, hashlib, io, json, os, shutil, sys, time, urllib.request, zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
CACHE_ROOT = os.environ.get('Y2K_THEMES_CACHE_ROOT', '').strip() or os.path.join(
    os.environ.get('XDG_CACHE_HOME', '').strip() or os.path.join(os.path.expanduser('~'), '.cache'),
    'y2k-agent-themes',
)
UP = os.environ.get('Y2K_THEMES_CACHE', '').strip() or os.path.join(CACHE_ROOT, 'upstream')
DEFAULT_DIST = os.environ.get('Y2K_THEMES_DIST', '').strip() or os.path.join(CACHE_ROOT, 'dist')
IDS = ['qq2006-classic', 'qq2007-hualun', 'qq2008-sky', 'qq-qzone-zangai', 'fzl-candy',
       'qq2007-zangai-goth', 'qq2008-zangai-pink', 'qqfarm', 'qqpet']
BAD_NICK = set('"\'\\<>;{}()')


def themes_dir():
    base = os.environ.get('T3CODE_HOME', '').strip() or os.path.join(os.path.expanduser('~'), '.t3')
    return os.path.join(base, 'userdata', 'themes')


def sha256(b): return hashlib.sha256(b).hexdigest()


def fetch(url):
    req = urllib.request.Request(url, headers={'User-Agent': 'y2k-agent-themes-installer'})
    for i in range(3):
        try:
            with urllib.request.urlopen(req, timeout=60) as r: return r.read()
        except OSError as e:
            if i == 2: sys.exit(f'下载失败：{url}\n  {e}\n  网络不通时可以设置 HTTPS_PROXY 后重试。')
            time.sleep(2 * (i + 1))


def ok(path, digest):
    return os.path.exists(path) and sha256(open(path, 'rb').read()) == digest


def save(dest, data, digest, src):
    if sha256(data) != digest: sys.exit(f'校验失败：{src}\n  上游文件变了，请提 issue。')
    path = os.path.join(UP, dest); os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, 'wb').write(data)


def ensure_assets():
    lock = json.load(open(os.path.join(HERE, 'assets.lock.json'), encoding='utf8'))
    todo = [f for f in lock['files'] if not ok(os.path.join(UP, f['dest']), f['sha256'])]
    for i, f in enumerate(todo, 1):
        print(f'\r下载素材 {i}/{len(todo)}', end='', flush=True)
        save(f['dest'], fetch(f['url']), f['sha256'], f['url'])
    if todo: print()
    for z in lock['zips']:
        if all(ok(os.path.join(UP, d), m['sha256']) for d, m in z['members'].items()): continue
        print(f'下载头像包 {z["repo"]}（约 1.8 MB）')
        data = fetch(z['url'])
        if sha256(data) != z['sha256']: sys.exit(f'校验失败：{z["url"]}')
        zf = zipfile.ZipFile(io.BytesIO(data))
        # 压缩包是 Windows 中文系统打的，文件名为 GBK 编码
        names = {(i.filename if i.flag_bits & 0x800 else i.filename.encode('cp437').decode('gbk')): i for i in zf.infolist()}
        for dest, m in z['members'].items(): save(dest, zf.read(names[m['name']]), m['sha256'], m['name'])


def check_nick(n):
    if not n or len(n) > 12 or set(n) & BAD_NICK or n != n.strip():
        sys.exit('--me 昵称：1–12 个字，不能含引号、反斜杠、括号、<>;{}')
    return n


def _resolve_nick(a):
    nick = a.me
    if nick and a.mars:
        if HERE not in sys.path:
            sys.path.insert(0, HERE)
        import mars
        nick = mars.to_mars(nick, style='classic')
    return check_nick(nick) if nick else None


def _run_codex(a, out_dir):
    src_dir = os.path.join(HERE, 'src')
    if src_dir not in sys.path:
        sys.path.insert(0, src_dir)
    import codex
    import codex_cdp

    # 轻量纯配色模式（--share / --json / --palette-only / --build-only）：零 Pillow 依赖
    if a.share or a.json or a.palette_only or a.build_only:
        codex_argv = ['--theme', a.theme]
        if a.config:
            codex_argv += ['--config', a.config]
        if a.appearance:
            codex_argv += ['--appearance', a.appearance]
        if a.force:
            codex_argv += ['--force']
        if a.uninstall:
            codex.main(codex_argv + ['--uninstall'])
        elif a.json:
            codex.main(codex_argv + ['--json'])
        elif a.share:
            codex.main(codex_argv + ['--share'])
        elif a.build_only:
            codex.main(codex_argv + ['--export', '--out', os.path.join(out_dir, 'codex')])
        else:
            codex.main(codex_argv + ['--apply'])
        return

    # 默认：完整 QQ 皮肤（本机回环 CDP 注入，不改 app.asar / 代码签名）
    cdp_argv = ['--theme', a.theme, '--port', str(a.port)]
    if a.status:
        codex_cdp.main(cdp_argv + ['--status'])
        return
    if a.uninstall or a.restore:
        if a.restart:
            cdp_argv.append('--restart')
        codex_cdp.main(cdp_argv + ['--restore'])
        return

    try:
        import PIL  # noqa: F401
    except ImportError:
        sys.exit('缺少 Pillow：先运行  python3 -m pip install --user pillow  ，或用 install.sh 一键安装。')
    nick = _resolve_nick(a) or '涐'
    ensure_assets()
    cdp_argv += ['--me', nick, '--apply']
    if a.appearance:
        cdp_argv += ['--appearance', a.appearance]
    if a.restart:
        cdp_argv.append('--restart')
    if a.screenshot:
        cdp_argv += ['--screenshot', a.screenshot]
    codex_cdp.main(cdp_argv)


def _run_dsh(a, out_dir):
    src_dir = os.path.join(HERE, 'src')
    if src_dir not in sys.path:
        sys.path.insert(0, src_dir)
    import dsh

    dsh_argv = ['--theme', a.theme, '--dsh-profile', a.dsh_profile]
    if a.status:
        dsh.main(dsh_argv + ['--status'])
        return
    if a.uninstall or a.restore:
        dsh.main(dsh_argv + ['--uninstall'])
        return

    try:
        import PIL  # noqa: F401
    except ImportError:
        sys.exit('缺少 Pillow：先运行  python3 -m pip install --user pillow  ，或用 install.sh 一键安装。')
    nick = _resolve_nick(a) or '涐'
    ensure_assets()
    dsh_argv += ['--me', nick]
    if a.appearance:
        dsh_argv += ['--appearance', a.appearance]
    if a.out:
        dsh_argv += ['--out', os.path.join(out_dir, 'dsh-plugin') if a.target == 'all' else out_dir]
    if a.build_only:
        dsh_argv.append('--build-only')
    dsh.main(dsh_argv)


def main(argv=None):
    ap = argparse.ArgumentParser(description='Y2K Agent Themes 安装器（支持 T3 Code、Codex Desktop 与 DeepSeek Harness）')
    ap.add_argument('--target', default='t3', choices=('t3', 'codex', 'dsh', 'all'), help='目标应用：t3（默认）、codex、dsh、all')
    ap.add_argument('--theme', default='qq2006-classic', choices=IDS, help='Codex Desktop / DSH 默认应用的主题 ID（默认 qq2006-classic）')
    ap.add_argument('--appearance', choices=('light', 'dark', 'system'), help='Codex Desktop / DSH 外观模式（light/dark/system）')
    ap.add_argument('--dsh-profile', default='both', help='DeepSeek Harness 目标 profile：both（默认）、desktop、web 或自定义名称')
    ap.add_argument('--port', type=int, default=9349, help='Codex Desktop 回环 CDP 端口（默认 9349）')
    ap.add_argument('--restart', action='store_true', help='Codex Desktop：重启 ChatGPT.app（安装时带回环 CDP，还原时不带 CDP）')
    ap.add_argument('--status', action='store_true', help='Codex Desktop / DSH：只读检查当前皮肤挂载/安装状态')
    ap.add_argument('--restore', action='store_true', help='Codex Desktop / DSH：移除完整皮肤并恢复官方原版界面')
    ap.add_argument('--screenshot', help='Codex Desktop：注入后保存真机截图 PNG 路径')
    ap.add_argument('--palette-only', action='store_true', help='Codex Desktop：仅写入官方 config.toml 配色版，不启动 CDP 完整皮肤')
    ap.add_argument('--json', action='store_true', help='Codex Desktop 配色版：输出可直接传给 write_settings 工具的 JSON')
    ap.add_argument('--share', action='store_true', help='Codex Desktop 配色版：只输出 codex-theme-v1 分享串')
    ap.add_argument('--force', action='store_true', help='Codex Desktop 配色版：即使正在运行也强制写入 config.toml')
    ap.add_argument('--config', help='Codex Desktop 配置文件路径（默认 $CODEX_HOME/config.toml 或 ~/.codex/config.toml）')
    ap.add_argument('--me', help='资料卡昵称里的名字（默认「涐」）')
    ap.add_argument('--mars', action='store_true', help='自动把 --me 昵称转成 2008 经典火星文')
    ap.add_argument('--dest', help='T3 Code 主题目录（默认 $T3CODE_HOME 或 ~/.t3 下的 userdata/themes）')
    ap.add_argument('--out', help='构建产物目录（默认本地缓存 dist/）')
    ap.add_argument('--build-only', action='store_true', help='只构建/导出，不安装到目标应用')
    ap.add_argument('--uninstall', action='store_true', help='删除/还原本项目安装的主题')
    a = ap.parse_args(argv)
    dest = a.dest or themes_dir()
    out_dir = a.out or DEFAULT_DIST

    if a.target == 'codex':
        _run_codex(a, out_dir)
        return
    if a.target == 'dsh':
        _run_dsh(a, out_dir)
        return

    if a.uninstall:
        gone = [p for i in IDS for p in (os.path.join(dest, i + '.json'), os.path.join(dest, i + '.png')) if os.path.exists(p)]
        for p in gone: os.remove(p); print('已删除', p)
        print('没有找到本项目的 T3 Code 主题文件。' if not gone else 'T3 Code 卸载完成。正在用的话，T3 Code 会退回默认主题。')
        if a.target == 'all':
            _run_codex(a, out_dir)
            _run_dsh(a, out_dir)
        return

    try:
        import PIL  # noqa: F401
    except ImportError:
        sys.exit('缺少 Pillow：先运行  python3 -m pip install --user pillow  ，或用 install.sh 一键安装。')
    nick = _resolve_nick(a)
    build_argv = ['--out', out_dir] + (['--me', nick] if nick else [])
    ensure_assets()
    print('构建主题…')
    src_dir = os.path.join(HERE, 'src')
    if src_dir not in sys.path:
        sys.path.insert(0, src_dir)
    import build
    build.main(build_argv)
    if a.build_only:
        print(f'已构建到 {out_dir}')
        if a.target == 'all':
            _run_codex(a, out_dir)
            _run_dsh(a, out_dir)
        return

    os.makedirs(dest, exist_ok=True)
    for i in IDS:
        for ext in ('.json', '.png'): shutil.copyfile(os.path.join(out_dir, i + ext), os.path.join(dest, i + ext))
    print(f'\n已安装 {len(IDS)} 套主题到 {dest}')
    print('打开 T3 Code → 设置 → 外观，在主题列表里选一套。没看到就重启一次 T3 Code。')
    if a.target == 'all':
        print()
        _run_codex(a, out_dir)
        print()
        _run_dsh(a, out_dir)


if __name__ == '__main__':
    main()
