"""Native application handoff. Never issue a chat message or invoke host Claude."""
import json, os, re, secrets, stat, subprocess, tempfile
from pathlib import Path
import project as p

APPS={'codex':Path('/Applications/ChatGPT.app'),'gemini':Path('/Applications/Antigravity.app'),
      'claude':Path('/Applications/Cage.app')}
BUNDLES={'codex':'com.openai.codex','gemini':'com.google.antigravity','claude':'io.github.lee-xeo.claude-cage'}

def application(who):
    import plistlib
    app=APPS[who]
    try:
        with (app/'Contents/Info.plist').open('rb') as src:info=plistlib.load(src)
    except (OSError,ValueError,plistlib.InvalidFileException):
        raise p.Stop('找不到桌面应用。请检查安装，或改用终端。')
    if info.get('CFBundleIdentifier')!=BUNDLES[who] or app.resolve()!=app:
        raise p.Stop('桌面应用标识或位置不符，已停止。')
    return app

def cage_app():
    out=subprocess.run([p.CAGE,'agent','request','GET','/api/claude-desktop'],cwd=p.ROOT,
                       capture_output=True,stdin=subprocess.DEVNULL,timeout=15)
    data=json.loads(out.stdout)
    if out.returncode or data.get('status')!='completed':raise p.Stop('无法读取 Cage 内桌面状态。')
    body=data['data']['body']
    if isinstance(body,str):body=json.loads(body)
    if body.get('installed') is not True:raise p.Stop('请先在 Cage 内安装 Claude Desktop。')

def check(folder,d,who):
    application(who)
    if who=='claude':
        p.preflight(folder,d,who)
        cage_app()

def open_window(folder,d,who):
    app=application(who)
    args=['/usr/bin/open','-a',str(app)]
    if who=='claude':
        # Activate the existing authorization only. Desktop Code has its own directory picker.
        if not d['registered'] or not p.registered(folder):raise p.Stop('Cage 中已经撤销项目绑定。')
        p.ready()
        p.call('project.open',dict(workspace=str(folder),activate=True,add=False))
        if not p.registered(folder):raise p.Stop('Cage 项目绑定状态变化，请核对。')
    elif who=='codex':
        args.append(str(folder))
    # Antigravity App uses its own multi-folder project selector, not the IDE CLI.
    r=subprocess.run(args,cwd=p.ROOT,capture_output=True,stdin=subprocess.DEVNULL,timeout=15)
    if r.returncode:raise p.Stop('macOS 未能打开该桌面应用。已停止，不会切换到其他模型。')

def begin(folder,d,who,progress):
    if d.get('desktop'):raise p.Stop('请先结束当前桌面接手。')
    check(folder,d,who)
    inventory={}
    if p.active(folder) is True or p.check(folder,d,inventory)!=progress:raise p.Stop('项目占用或记录发生变化，请刷新。')
    previous,prior=d['owner'],d.get('brief','')
    p.handoff(folder,d,who,progress,inventory)
    try:
        if who=='claude' and (previous!=who or prior!=d.get('brief','')):p.preflight(folder,d,who)
        d['desktop']={'id':secrets.token_hex(16),'who':who,'rev':p.revision(d,progress)}
        p.persist(folder,d)
        open_window(folder,d,who)
    except BaseException:
        d.pop('desktop',None)
        if d['owner']!=previous or prior!=d.get('brief',''):p.switch(folder,d,previous,brief=prior)
        else:p.persist(folder,d)
        raise

def exact(d,req):
    session=d.get('desktop') or {}
    if not session or session['id']!=req.get('session') or session['who']!=d['owner']:
        raise p.Stop('桌面接手记录已变化，请刷新。')
    return session

def release(folder,d,req):
    session=exact(d,req)
    if req.get('stopped') is not True:raise p.Stop('请确认桌面任务已停止写入。')
    try:
        inventory={}
        progress=p.check(folder,d,inventory)
        phase='updated' if p.revision(d,progress)!=session['rev'] else 'unchanged'
        if p.active(folder) is not True:
            p.handoff(folder,d,d['owner'],progress,inventory)
    except (OSError,ValueError,p.Stop):phase='interrupted'
    d.pop('desktop')
    p.persist(folder,d)
    return phase

# Explicit, user-selected materials only. Never recursively import a workspace.
FORMATS=set('pdf docx xlsx pptx txt md csv tsv png jpg jpeg webp heic gif'.split())
SENSITIVE=re.compile(r'(?i)密码|密钥|助记词|恢复码|私钥|凭据|身份验证|令牌|api[ _-]?key|password|credential|secret|private[ _-]?key|recovery[ _-]?key|keychain|\.env|id_rsa')
def import_one(folder,path):
    src=Path(path)
    name=p.safe(src.name)
    if (not src.is_absolute() or src.is_symlink() or name.startswith('.') or
        src.suffix.lower()[1:] not in FORMATS or SENSITIVE.search(name) or
        name.lower() in {'agents.md','claude.md','gemini.md','writer.md','progress.md','decisions.md','mac-setup.md'}):
        raise p.Stop('仅支持普通文档、表格或图片，不可导入配置、链接或疑似凭据文件。')
    source=os.open(src,os.O_RDONLY|os.O_NOFOLLOW|os.O_NONBLOCK)
    with os.fdopen(source,'rb') as f:
        info=os.fstat(source)
        if not stat.S_ISREG(info.st_mode) or info.st_nlink!=1:raise p.Stop('拒绝链接或特殊文件。')
        # Stage outside the shared tree. Publish with a no-overwrite operation.
        with tempfile.NamedTemporaryFile(dir=p.STATE) as tmp:
            tail=''
            while True:
                data=f.read(65536)
                if not data:break
                if src.suffix.lower() in {'.txt','.md','.csv','.tsv'}:
                    scan=tail+data.decode('utf8','replace')
                    p.safe(scan)
                    tail=scan[-256:]
                tmp.write(data)
            tmp.flush()
            root=os.open(folder,os.O_DIRECTORY|os.O_NOFOLLOW)
            try:
                try:os.mkdir('资料',0o700,dir_fd=root)
                except FileExistsError:pass
                dest=os.open('资料',os.O_DIRECTORY|os.O_NOFOLLOW,dir_fd=root)
                try:
                    os.link(tmp.name,name,dst_dir_fd=dest,follow_symlinks=False)
                except FileExistsError:raise p.Stop('资料中已有同名文件，未覆盖。')
                finally:os.close(dest)
            finally:os.close(root)
    return name

def add(folder,d,req):
    if d.get('desktop'):exact(d,req)
    elif req.get('session'):raise p.Stop('交接状态已改变，请刷新。')
    paths=req.get('paths')
    if not isinstance(paths,list) or not paths or not all(type(path)==str for path in paths):
        raise p.Stop('请选择要复制的资料。')
    p.check(folder,d)
    copied=[];reasons=[]
    for path in paths:
        try:copied.append(import_one(folder,path))
        except p.Stop as e:reasons.append(str(e))
        except OSError:reasons.append('文件不可读或目录异常。')
    if not copied:raise p.Stop(reasons[0])
    return dict(ok=True,folder=str(folder/'资料'),files=copied,skipped=len(reasons),reason=next(iter(reasons),''))
