"""Mac-only public keyword search. No shared-project inputs or Claude/Agent Cast integration."""
from concurrent.futures import ThreadPoolExecutor
import csv, datetime, json, re, tempfile, unicodedata
from pathlib import Path
from urllib import parse, request

SOURCES={'Europe PMC':'https://www.ebi.ac.uk/europepmc/webservices/rest/search',
         'Crossref':'https://api.crossref.org/works'}
LIMIT=15

class NoRedirect(request.HTTPRedirectHandler):
    def redirect_request(self,*args):
        return None

def query_text(value):
    if not isinstance(value,str):raise ValueError()
    q=unicodedata.normalize('NFKC',value.strip())
    if (not 2<=len(q)<=160 or not re.fullmatch(r"""[\w '"()‘’“”+,-]+""",q)
            or not any(x.isalpha() for x in q) or re.search(r'\d{6}|(?i:api[_ -]?key|password|secret|bearer|token|patient[_ -]?id|病历号|住院号)',q)):
        raise ValueError()
    return q

def fetch(source,q):
    params=({'query':q,'format':'json','pageSize':LIMIT} if source=='Europe PMC'
            else {'query.bibliographic':q,'rows':LIMIT,'select':'DOI,title,author,published,container-title'})
    url=SOURCES[source]+'?'+parse.urlencode(params)
    req=request.Request(url,headers={'Accept':'application/json','User-Agent':'AgentCastResearch/1.3'})
    with request.build_opener(NoRedirect()).open(req,timeout=30) as r:
        raw=r.read(4_000_001)
    if len(raw)>4_000_000:raise ValueError()
    body=json.loads(raw)
    entries=body['resultList']['result'] if source=='Europe PMC' else body['message']['items']
    if not isinstance(entries,list):raise ValueError()
    return entries[:LIMIT]

def plain(value):
    text=unicodedata.normalize('NFKC',str(value or ''))
    text=''.join(' ' if unicodedata.category(ch) in {'Cc','Cf'} else ch for ch in text)
    text=' '.join(re.sub('<[^>]*>',' ',text).split())[:700]
    return "'"+text if text.startswith(('=','-','+','@')) else text

def record(source,item):
    if source=='Europe PMC':
        title,year,journal,doi,pmid=[plain(item.get(k)) for k in ('title','pubYear','journalTitle','doi','pmid')]
        authors=[plain(a) for a in (item.get('authorString') or '').split(', ') if a.strip()]
    else:
        title=plain((item.get('title') or [''])[0])
        year=plain(item.get('published',{}).get('date-parts',[['']])[0][0])
        journal=plain((item.get('container-title') or [''])[0])
        doi,pmid=plain(item.get('DOI')),''
        authors=[plain(' '.join([a.get('family') or a.get('name') or '',a.get('given') or ''])) for a in (item.get('author') or [])]
    if not title:raise ValueError()
    doi=re.sub('^https?://(dx\\.)?doi.org/','',doi.lower())
    return dict(title=title,year=year if re.fullmatch(r'\d{4}',year) else '',
                journal=journal,authors=[a for a in authors if a],
                doi=doi if re.fullmatch(r'10\.\d{4,9}/\S+',doi) else '',
                pmid=pmid if pmid.isdigit() else '',source=source)

def merge(rows):
    # Different publication IDs can denote preprint and journal versions. Preserve both.
    out=[]
    for r in rows:
        def same(x):
            if x['doi'] and r['doi']:return x['doi']==r['doi']
            if x['pmid'] and r['pmid']:return x['pmid']==r['pmid']
            return (x['year'] and x['year']==r['year'] and len(r['title'])>20
                    and x['title'].casefold().rstrip('.')==r['title'].casefold().rstrip('.'))
        prior=next((x for x in out if same(x)),None)
        if not prior:
            out.append(dict(r))
            continue
        if r['source'] not in prior['source'].split(' + '):prior['source']+=' + '+r['source']
        for k in ('doi','pmid','journal','authors','year'):
            if not prior[k]:prior[k]=r[k]
    return out

def search(query,root):
    q=query_text(query)
    stamp=datetime.datetime.now(datetime.timezone.utc)
    stats={}
    rows=[]
    with ThreadPoolExecutor(max_workers=2) as pool:
        jobs={s:pool.submit(fetch,s,q) for s in SOURCES}
        for source,job in jobs.items():
            try:items=job.result()
            except Exception:
                stats[source]='请求失败'
                continue
            valid=0
            for item in items:
                try:rows.append(record(source,item))
                except (IndexError,AttributeError,KeyError,TypeError,ValueError):continue
                valid+=1
            stats[source]=str(valid)+' 条'+('，部分记录无法解析' if valid<len(items) else '')
    rows=merge(rows)
    report=' · '.join(f'{s} {v}' for s,v in stats.items())
    if not rows:return {'problem':report+'。没有可用记录，请检查网络或调整关键词。'}
    base=root/'var/literature'
    if base.resolve()!=base:raise ValueError()
    base.mkdir(mode=0o700,parents=True,exist_ok=True)
    folder=Path(tempfile.mkdtemp(dir=base,prefix=stamp.strftime('%Y%m%d-%H%M%S-')))
    dest=folder/('papers-'+folder.name+'.csv')
    with dest.open('x',encoding='utf-8',newline='') as c,(folder/'papers.ris').open('x',encoding='utf8') as b:
        w=csv.writer(c)
        w.writerow(['title','year','authors','journal','doi','pmid','source','检索日期UTC','关键词','筛选状态','全文证据位置'])
        for x in rows:
            w.writerow([x['title'],x['year'],'; '.join(x['authors']),x['journal'],x['doi'],x['pmid'],x['source'],
                        stamp.date().isoformat(),plain(q),'待筛选','未核对全文'])
            b.write('TY  - GEN\n')
            for key,tag in [('title','TI'),('year','PY'),('journal','JO'),('doi','DO'),('pmid','AN')]:
                if x[key]:b.write(tag+'  - '+x[key]+'\n')
            for author in x['authors']:b.write('AU  - '+author+'\n')
            b.write('ER  - \n\n')
    (folder/'search.txt').write_text(stamp.isoformat()+'\n'+q+'\n'+report+f'\n每源前 {LIMIT} 条，合并后 {len(rows)} 条。仅为题录，须核对原文。',encoding='utf8')
    return dict(folder=str(folder),file=str(dest),count=len(rows),report=report)
