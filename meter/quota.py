#!/usr/bin/python3
"""Local-only account quotas. No chat requests or reading authentication material."""
import concurrent.futures, datetime, json, os, re, subprocess, sys, tempfile, time
from pathlib import Path

HOME = Path.home()
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
import cage_guard
CACHE = ROOT/'var'/'limits.json'
CAGE = '/Applications/Cage.app/Contents/Resources/cage'
PROVIDERS = ('Claude','Codex','Gemini')


def window(used,reset):
    if type(used) not in (float,int) or not 0<=used<=100:
        return None
    if isinstance(reset,str) and reset:
        try:
            reset=int(datetime.datetime.fromisoformat(reset.replace("Z","+00:00")).timestamp())
        except ValueError:
            reset=None
    reset=reset if isinstance(reset,(int,float)) and reset>0 else None
    if reset and reset<=time.time():
        return None
    return {'used':round(used,2),'reset':reset}


def exchange(cmd, requests, cwd, control=False):
    """No prompts. Only init and usage RPCs are ever sent. Bound the full exchange."""
    import selectors
    end=time.monotonic()+24
    with subprocess.Popen(cmd,cwd=cwd,stdin=subprocess.PIPE,stdout=subprocess.PIPE,
                          stderr=subprocess.DEVNULL,bufsize=0) as p, selectors.DefaultSelector() as sel:
        sel.register(p.stdout,selectors.EVENT_READ)
        buf=b''
        try:
            for req in requests:
                p.stdin.write((json.dumps(req)+'\n').encode())
                rid=req.get('request_id' if control else 'id')
                if rid is None:continue
                while True:
                    if b'\n' not in buf:
                        if not sel.select(max(0,end-time.monotonic())):raise TimeoutError()
                        chunk=os.read(p.stdout.fileno(),65536)
                        if not chunk or len(buf)>8000000:raise ValueError()
                        buf+=chunk
                        continue
                    line,buf=buf.split(b'\n',1)
                    msg=json.loads(line)
                    if control:
                        if msg.get('type') in ('assistant','user'):raise ValueError()
                        event=msg.get('response',{})
                        if event.get('request_id')!=rid:continue
                        if event['subtype']!='success':raise ValueError()
                        result=event['response']
                    else:
                        if msg.get('id')!=rid:continue
                        result=msg['result']
                    break
            return result
        finally:
            p.stdin.close()
            try:p.wait(timeout=2)
            except subprocess.TimeoutExpired:
                p.terminate()
                try:p.wait(timeout=1)
                except subprocess.TimeoutExpired:p.kill()


def claude():
    guest=cage_guard.empty_guest(HOME)
    status=subprocess.run([CAGE,'agent','call','status'],stdin=subprocess.DEVNULL,stderr=subprocess.DEVNULL,
                          stdout=subprocess.PIPE,timeout=10)
    status.check_returncode()
    response=json.loads(status.stdout)
    if response.get('status')!='completed':raise ValueError('offline')
    cage_guard.verify(response['data'])
    cmd=[CAGE,'claude','-p','--tools','','--strict-mcp-config','--disable-slash-commands',
         '--no-chrome','--settings','{"disableAllHooks":true}','--no-session-persistence',
         '--verbose','--input-format','stream-json','--output-format','stream-json']
    requests=[{"type":"control_request","request_id":str(i),"request":r} for i,r in enumerate([
        dict(subtype='initialize',hooks={},sdkMcpServers=[]),dict(subtype='get_usage',skip_behaviors=True)])]
    raw=exchange(cmd,requests,guest,True)
    if raw.get("rate_limits_available") is False:raise ValueError()
    limits=raw["rate_limits"]
    ret={}
    for k,name in [('five_hour','short'),('seven_day','week')]:
        item=limits.get(k) or {}
        used=item.get('utilization_precise')
        ret[name]=window(item.get('utilization') if used is None else used,item.get('resets_at'))
    return ret


def codex():
    codex_path=ROOT/'bin/codex' if (ROOT/'bin/codex').is_file() else HOME/'.local/bin/codex'
    raw=exchange([str(codex_path),'app-server','--listen','stdio://'],[
        {"id":0,"method":"initialize","params":{"clientInfo":{"name":"cast_quota","version":"1.0"}}},
        {"method":"initialized","params":{}},{"id":1,"method":"account/rateLimits/read"}],ROOT)
    limits=(raw.get("rateLimitsByLimitId") or {}).get("codex") or raw['rateLimits']
    ret={}
    for k in ['primary','secondary']:
        item=limits.get(k) or {}
        duration=item.get("windowDurationMins")
        if duration in (300,10080):
            ret['short' if duration==300 else 'week']=window(item.get("usedPercent"),item.get("resetsAt"))
    return ret


def gemini():
    raw=subprocess.check_output([str(ROOT/'bin/agy'),'usage','--json'],cwd=ROOT,stdin=subprocess.DEVNULL,
                                stderr=subprocess.DEVNULL,timeout=24)
    data=json.loads(raw)
    if data.get("num_turns",0)!=0:raise ValueError()
    ret={}
    for line in data['response'].splitlines():
        fields=line.split('\t')
        if len(fields)<3 or fields[0].strip().lower()!='gemini models':continue
        key={'five hour limit remaining':'short','weekly limit remaining':'week'}.get(fields[1].strip().lower())
        if key and re.fullmatch(r'[0-9]+(?:\.[0-9]+)?%',fields[2].strip()):
            ret[key]=window(100-float(fields[2].strip()[:-1]),fields[3].strip() if len(fields)>3 else None)
    return ret


def snapshot(force=False):
    now=int(time.time())
    try:old=json.loads(CACHE.read_text())['accounts']
    except Exception:old={}
    def check(name):
        prev=old.get(name,{})
        age=now-prev.get('at',0)
        expiry=any((prev.get(k) or {}).get('reset') and prev[k]['reset']<=now for k in ('short','week'))
        if not force and not expiry and 0<=age<180 and not prev.get('error'):return prev
        try:
            data={'Claude':claude,'Codex':codex,'Gemini':gemini}[name]()
            if not any(data.values()):raise ValueError()
            return dict(data,at=int(time.time()))
        except Exception as exc:
            error={'folder':'检查已共享的默认空目录','offline':'检查 Cage 网络及解锁状态'}.get(str(exc),'刷新失败')
            ret={'at':prev.get('at',0),'error':error}
            if 0<=age<3600:
                for k in ('short','week'):
                    x=prev.get(k)
                    if x and (not x.get('reset') or x['reset']>now):ret[k]=x
            return ret
    with concurrent.futures.ThreadPoolExecutor(3) as pool:
        accounts=dict(zip(PROVIDERS,pool.map(check,PROVIDERS)))
    data={'accounts':accounts}
    with tempfile.NamedTemporaryFile('w',dir=CACHE.parent,delete=False) as f:
        json.dump(data,f,ensure_ascii=False)
    os.replace(f.name,CACHE)
    return data


if __name__=='__main__':
    os.umask(0o077)
    sys.path.insert(0,str(Path(__file__).resolve().parent))
    from tokens import history
    if '--cached' in sys.argv:
        try:d=json.loads(CACHE.read_text())
        except (ValueError,OSError):d={'accounts':{}}
    else:d=snapshot('--refresh' in sys.argv)
    try:d['recent']=history()
    except Exception:d['recent']=[]
    if '--json' in sys.argv:print(json.dumps(d,ensure_ascii=False))
    else:
        for name,acct in d['accounts'].items():
            print('GPT' if name=='Codex' else name,acct.get('error',''))
            for k,label in [('short','5 小时'),('week','7 天')]:
                w=acct.get(k)
                print('  ',label,'未提供' if not w else f"已用 {w['used']:g}%   剩余 {100-w['used']:g}%   "+(time.strftime("重置 %m/%d %H:%M",time.localtime(w['reset'])) if w['reset'] else ''))
