"""Native application handoff. Never issue a chat message or invoke host Claude."""
import json, secrets, subprocess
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
    p.handoff(folder,d,who,progress,inventory,claim=True)
    try:
        p.confirm_claim(folder,d,progress)
        if who=='claude' and (p.cloud() or previous!=who or prior!=d.get('brief','')):p.preflight(folder,d,who)
        d['desktop']={'id':secrets.token_hex(16),'who':who,'rev':p.revision(d,progress)}
        p.persist(folder,d)
        open_window(folder,d,who)
    except BaseException:
        d.pop('desktop',None)
        if p.cloud() or d['owner']!=previous or prior!=d.get('brief',''):p.switch(folder,d,previous,brief=prior)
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
        elif p.cloud():raise p.Stop('请先退出本项目的 Cage 终端。')
    except (OSError,ValueError,p.Stop):
        if p.cloud():raise
        phase='interrupted'
    d.pop('desktop')
    p.persist(folder,d)
    return phase
