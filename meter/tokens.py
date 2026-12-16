"""Only handle local Agent Cast run IDs. Never store conversational content."""
import json, re, sqlite3, datetime, collections, os
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parents[1]
HOME = Path.home()
ID = re.compile('[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}')

def get_codex(session,date):
    folder=HOME/'.codex/sessions'
    for delta in [0,-1,1]:
        day=folder/(date+datetime.timedelta(days=delta)).strftime("%Y/%m/%d")
        path=next(day.glob("rollout-*-"+session+".jsonl"),None)
        if path and not path.is_symlink():break
    else:return None
    last=None
    with path.open('rb') as f:
        for line in f:
            if b'"token_count"' not in line:continue
            d=json.loads(line).get('payload',{})
            if d.get('type')=='token_count' and d.get('info'):
                last=d['info']['total_token_usage']
    if not last:return None
    return (last['total_tokens'],last.get('cached_input_tokens',0),last.get('output_tokens',0))

# Antigravity gen_metadata field numbers checked against T3's antigravityUsageReader.
# Read only usage counters, no conversation text. Count a generation just once.
def fields(raw):
    i=0
    def varint():
        nonlocal i
        value=0
        for offset in range(0,70,7):
            b=raw[i]
            i+=1
            value|=(b&127)<<offset
            if not b&128:return value
        raise ValueError()
    out=collections.defaultdict(list)
    while i<len(raw):
        key=varint()
        tag,wire=key>>3,key&7
        if wire==0:out[tag].append(varint())
        elif wire in (1,5):i+=8 if wire==1 else 4
        elif wire==2:
            size=varint()
            if i+size>len(raw):raise ValueError()
            out[tag].append(raw[i:i+size]);i+=size
        else:raise ValueError()
    return out

def get_gemini(session,date):
    path=HOME/'.gemini/antigravity-cli/conversations'/(session+'.db')
    if not path.is_file() or path.is_symlink():return None
    db=sqlite3.connect('file:'+quote(str(path))+'?mode=ro&immutable=1',uri=True)
    total=cache=output=0
    try:
        for row, in db.execute('SELECT data FROM gen_metadata'):
            entry=fields(fields(row)[1][0])
            blocks=entry[4]+[b for r in entry[17] for b in fields(r)[2]]
            for block in blocks:
                f=fields(block)
                def n(k):
                    val=f.get(k,[0])[0]
                    if type(val)!=int or val>1000000000:raise ValueError()
                    return val
                out=max(n(3),n(9)+n(10))
                total+=n(2)+n(4)+n(5)+out
                cache+=n(5)
                output+=out
    finally:db.close()
    if total:return (total,cache,output)


def history(days=7):
    today=datetime.date.today()
    rows=[]
    counted=set()
    for run in sorted((ROOT/'runs').iterdir(),reverse=True):
        match=re.fullmatch(r'(?:chat-)?(\d{8})-(\d{4})\d{2}-[\w-]+',run.name)
        if not match or not run.is_dir() or run.is_symlink():continue
        date=datetime.datetime.strptime(match[1],'%Y%m%d').date()
        if not 0<=(today-date).days<days:continue
        row={'date':date.isoformat(),'time':match[2][:2]+':'+match[2][2:],'id':run.name}
        for member,reader,key in [('codex',get_codex,'Codex'),('antigravity',get_gemini,'Gemini')]:
            f=run/(member+'.json')
            if not f.is_file() or f.is_symlink():
                if (run/(member+'.task')).is_file():row[key]=None
                continue
            row[key]=None
            try:
                session=json.loads(f.read_text())['session']
                # Both readers return lifetime session totals, including follow-up turns.
                if isinstance(session,str) and ID.fullmatch(session) and (member,session) not in counted:
                    row[key]=reader(session,date)
                    if row[key] is not None:
                        counted.add((member,session))
            except (KeyError,IndexError,TypeError,OSError,ValueError,sqlite3.Error):pass
        if 'Codex' in row or 'Gemini' in row:rows.append(row)
    rows.sort(key=lambda r:(r['date'],r['time']),reverse=True)
    return rows

if __name__=="__main__":print(json.dumps(history(),indent=2))
