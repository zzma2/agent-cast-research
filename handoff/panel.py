"""Local bridge for the AppKit handoff window. No listener, shell input or chat submission."""
from pathlib import Path
import contextlib, json, os, re, secrets, subprocess, sys, time
sys.path.insert(0,str(Path(__file__).resolve().parent))
import project as p
import desktop

TTL=45
SCRIPT='''#!/bin/zsh -f
set -eu
cd "${0:A:h}/../../.."
exec /usr/bin/python3 -I -B handoff/panel.py "${0:t:r}"
'''
def desk():
    p.directories()
    base=p.STATE/'.panel'
    if base.is_symlink():raise p.Stop('接手记录目录异常。')
    base.mkdir(mode=0o700,exist_ok=True)
    return base

def read(path):
    try:return json.loads(path.read_text())
    except (ValueError,OSError):return {}

def event(name):
    return read(desk()/(name+'.json'))

def record(name,phase,who,**other):
    p.save(desk()/(name+'.json'),json.dumps(dict(phase=phase,who=who,at=int(time.time()),**other)))

def remember(name):
    p.save(desk()/'last',p.verify_name(name))

def discard(key):
    if re.fullmatch('[a-f0-9]{32}',key):
        for ext in ['.command','.request']:
            (desk()/(key+ext)).unlink(missing_ok=True)

def pending(name):
    info=event(name)
    if info.get('phase')!='waiting':return False
    if 0<=time.time()-info['at']<=TTL:return True
    discard(info['key'])
    record(name,'expired',info['who'])
    return False

def issue(name,who,rev,unknown=False):
    # The executable is constant. Even the project name never appears in shell code.
    key=secrets.token_hex(16)
    path=desk()/(key+'.command')
    req=dict(name=name,who=who,rev=rev,at=int(time.time()),unknown=unknown)
    p.save(desk()/(key+'.request'),json.dumps(req))
    p.save(path,SCRIPT)
    path.chmod(0o700)
    record(name,'waiting',who,key=key)
    return key

def consume(key):
    if not re.fullmatch('[0-9a-f]{32}',key):raise p.Stop('启动编号无效。')
    src=desk()/(key+'.request')
    req=read(src)
    if not req:raise p.Stop('请求已过期或使用过，请回到项目接手窗口。')
    name=p.verify_name(req['name'])
    who=req['who']
    if who not in p.NAMES:raise p.Stop('未知客户端。')
    # unlink is a single-consumer claim. Keep the pending flag until the lock is held.
    try:src.unlink()
    except FileNotFoundError:raise p.Stop('请勿重复打开同一请求。')
    discard(key)
    if event(name).get('key')!=key or not 0<=time.time()-req['at']<=TTL:
        raise p.Stop('请求已过期，请从窗口重新启动。')
    def report(phase,**extra):
        with contextlib.suppress(OSError,p.Stop):
            record(name,phase,who,**extra)
    try:
        def claimed():
            if event(name).get('key')!=key or not 0<=time.time()-req['at']<=TTL:
                raise p.Stop('请求过期或已取消。')
            report('starting')
        p.launch(name,who,expected=req['rev'],report=report,unknown_ok=req['unknown'],claim=claimed)
    except BaseException as exc:
        if event(name).get('key',key)==key:
            report('failed',error=str(exc) if isinstance(exc,p.Stop) else '启动未完成。请检查客户端、目录及权限。')
        raise

def names():
    return p.projects()

def inspect(name):
    if p.needs_setup(name):
        folder=p.validated(p.BASE/name)
        return dict(name=name,setup=True,identity=p.identity(folder),custom=(folder/'AGENTS.md').exists(),
                    chooseOwner=not (folder/'WRITER.md').exists())
    folder,d=p.load(name)
    busy=False
    try:
        with p.lock(name):busy=pending(name)
    except p.Stop:busy=True
    session=d.get('desktop') or {}
    if session:busy=True
    warning=''
    auto=''
    inventory={}
    try:
        progress=p.check(folder,d,inventory)
        auto=p.checkpoint(folder,d,progress,inventory)
        if p.cloud() and not auto and d.get('brief','').startswith('自动记录') and d.get('prior_progress')==p.recovery.digest(progress):
            auto=d['brief'].removesuffix(p.recovery.GUIDE).rstrip()
    except (OSError,p.Stop,ValueError) as e:
        if not session:raise
        progress=''
        warning=str(e) if isinstance(e,p.Stop) else '进度文件不可用，请核对项目。'
    base,memo=p.parts(progress)
    native=False if busy else p.active(folder)
    info=event(name)
    try:bound=bool(d['registered'] and p.registered(folder))
    except (p.Stop,KeyError,ValueError,OSError):bound=False
    try:healthy=bound and bool(p.ready())
    except (KeyError,ValueError,p.Stop,OSError,subprocess.SubprocessError):healthy=False
    phase='desktop' if session else info.get('phase','')
    if phase in ('starting','running','waiting') and not busy:phase='interrupted'
    initial=base==p.TEMPLATES['PROGRESS.md'].rstrip()
    if auto:
        history=base.removeprefix('# 进度\n') if not initial else ('请按下方补记核对。' if memo else '尚无任务说明，请补一句目标。')
        base=auto+'\n\n'+history
        if phase=='unchanged':phase='recovery'
    return dict(name=name,owner=d['owner'],busy=busy or native is True,native=native is True,
        unknown=native is None,bound=bound,healthy=healthy,canBind=not d['registered'],
        session=session.get('id',''),warning=warning,phase=phase,who=session.get('who',info.get('who','')),error=info.get('error',''),at=info.get('at',0),
        rev=p.revision(d,progress),body=base,memo=memo,auto=auto,autoInitial=initial,
        initial=initial and not auto,modified=0 if warning else int((folder/'PROGRESS.md').stat().st_mtime))

def dispatch(req):
    action=req['action']
    p.directories()
    name=req.get('name','')
    if action=='view':
        items=names()
        if not items:return dict(projects=[],cloud=p.cloud())
        last=desk()/'last'
        if not name and last.is_file():name=last.read_text()
        if name not in items:name=items[0]
        try:
            row=inspect(name)
            if req.get('remember'):remember(name)
            return dict(projects=items,cloud=p.cloud(),**row)
        except (p.Stop,KeyError,ValueError,OSError,subprocess.SubprocessError) as exc:
            return dict(name=name,projects=items,cloud=p.cloud(),problem=str(exc) if isinstance(exc,p.Stop) else '无法读取项目，请检查文件及权限。')
    p.verify_name(name)
    if action=='connect':
        p.connect(name,req.get('identity'),req.get('owner','claude'))
        remember(name)
        return dict(ok=True)
    if action in ('create','bind'):
        owner=req.get('owner','claude')
        if action=='create':p.init(name,owner)
        remember(name)
        if action=='bind':p.register(name,quiet=True,reviewed=req.get('rev'))
        elif owner=='claude':p.register(name,quiet=True)
        return dict(ok=True)
    if action=='folder':
        folder=p.validated(p.BASE/name) if p.cloud() else p.load(name)[0]
        return dict(path=str(folder))
    with p.lock(name):
        if action=='cancel':
            info=event(name)
            if info.get('key')==req['key'] and info.get('phase')=='waiting':
                discard(req['key'])
                record(name,'failed',info['who'],error='终端未打开，请检查 .command 文件的默认应用。')
            return dict(ok=True)
        if pending(name):raise p.Stop('正在等待终端，请勿重复启动。')
        folder,d=p.load(name)
        if action=='release':
            phase=desktop.release(folder,d,req)
            record(name,phase,d['owner'])
            return dict(ok=True)
        if action=='front':
            desktop.exact(d,req)
            if p.cloud():p.check(folder,d)
            desktop.check(folder,d,d['owner'])
            desktop.open_window(folder,d,d['owner'])
            return dict(ok=True)
        if d.get('desktop'):raise p.Stop('请先结束桌面接手。')
        if action not in ('launch','save','desktop'):raise p.Stop('未知操作。')
        who=req.get('who')
        if who not in p.NAMES:raise p.Stop('请先选择客户端。')
        native=p.active(folder)
        if native:raise p.Stop('该项目在 Cage 中仍有终端。请退出后刷新。')
        if native is None and not req.get('unknown'):raise p.Stop('Cage 状态变化，请刷新并确认没有其他写入。')
        inventory={}
        progress=p.check(folder,d,inventory)
        if p.revision(d,progress)!=req.get('rev'):raise p.Stop('项目进度或主写者已变化，请刷新后核对。')
        if action in ('desktop','launch') and who=='claude':
            if not d['registered'] or not p.registered(folder):raise p.Stop('请先在 Cage 确认项目绑定。')
            p.ready()
        if p.cloud():
            p.onedrive.ready(folder)
            if p.check(folder,d)!=progress:raise p.Stop('同步记录已变化，请刷新。')
        result=p.updated(progress,req['memo'])
        if result!=progress:
            # Preserve the ordering of saved work before a memo changes the file's timestamps.
            p.checkpoint(folder,d,progress,inventory,commit=True)
            if p.readfile(folder,'PROGRESS.md')!=progress:raise p.Stop('进度已变化，请刷新后核对。')
            p.save(folder/'PROGRESS.md',result)
        remember(name)
        if action=='save':
            record(name,'saved',d['owner'])
            return dict(ok=True)
        if action=='desktop':
            desktop.begin(folder,d,who,result)
            return dict(ok=True,session=d['desktop']['id'])
        key=issue(name,who,p.revision(d,result),unknown=native is None)
        return dict(ok=True,key=key)

def main():
    os.umask(0o077)
    if len(sys.argv)==2:
        try:consume(sys.argv[1])
        except (KeyboardInterrupt,EOFError):print('已退出。')
        except p.Stop as e:print('已停止。',e);sys.exit(1)
        except Exception:print('启动未完成。请返回交接窗口查看状态。');sys.exit(1)
    else:
        try:out=dispatch(json.load(sys.stdin))
        except p.Stop as e:out=dict(problem=str(e))
        except Exception:out=dict(problem='操作未完成，请检查项目文件或 Cage 状态后刷新。')
        print(json.dumps(out,ensure_ascii=False))
if __name__=='__main__':main()
