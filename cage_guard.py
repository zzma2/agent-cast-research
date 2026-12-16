"""Offline validation of status returned by the installed Cage CLI."""
import json
from pathlib import Path

CHECKS = frozenset('egress_policy proxy_transport dns_transport guest_settings browser_settings filesystem_boundary management_boundary fail_closed udp_policy ipv6_policy exit_consistency'.split())

def verify(data):
    if not all(data.get(k) is True for k in ('ready','network_open','vm_running')):
        raise ValueError('offline')
    checks=[c for c in data.get('safety',{}).get('report',{}).get('checks',[]) if c.get('critical')]
    if not CHECKS.issubset({c.get('id') for c in checks}) or any(c.get('state')!='passed' for c in checks):
        raise ValueError('offline')
    return len({c['id'] for c in checks})

def empty_guest(home):
    """Never let a quota request or standalone prompt create a fresh directory grant."""
    guest=home/'.claude-cage-downloads'
    profile=home/'.claude-cage'
    environment=json.loads((profile/'environment.json').read_text())
    projects=json.loads((profile/'projects.json').read_text())
    paths=[Path(x) for x in projects['paths']]
    groups=[g for g in projects.get('groups',[]) if g.get('workspace')==str(guest)]
    if (not guest.is_dir() or guest.resolve()!=guest or environment.get('directory')!=str(guest)
        or guest not in paths or any(p in guest.parents or guest in p.parents for p in paths)
        or any(g.get('folders')!=[str(guest)] for g in groups)
        or any(f.name!='.DS_Store' or f.is_symlink() or not f.is_file() or f.stat().st_nlink!=1 for f in guest.iterdir())):
        raise ValueError('folder')
    return guest
