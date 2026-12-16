"""Offline native CLI fixture. Reads its own copy, modifies it and executes a test."""
import json, os, re, subprocess, sys, time
from pathlib import Path

args=sys.argv[2:]
codex=sys.argv[1]=='codex'
if args[0]=='sandbox':
    assert 'cast' in args and 'permissions.cast.network.enabled=false' in args
    print('restricted')
    sys.exit()
text=sys.stdin.read() if codex else args[args.index('-p')+1]
assert 'Never share' not in text and str(Path.cwd()) not in text
assert 'Draft only.' not in text and 'return 1' not in text
assert not (Path('lib/.env').exists() or Path('lib/raw.csv').exists())
shared='"parallel"' in text or '"identical"' in text
if shared:
    assert Path('extra.md').read_text()=='Common context'
    assert Path('draft.md').read_text()=='Draft only.\n'
    assert not Path('data').exists()
    assert not Path('CLAUDE.md').exists()
    assert Path('lib/util.py').read_text()=='def value():\n    return 1\n'
else:
    assert not Path('extra.md').exists()
assert not Path('lib/AGENTS.md').exists()
assert not os.environ.get('GH_TOKEN')
ticket=re.search('回执 ([0-9a-f]{8})',text)[1]
if codex:
    assert '--ignore-user-config' in args and 'permissions.cast.network.enabled=false' in args
    if not shared:assert not Path('draft.md').exists() and not Path('paper').exists()
    source=Path('lib/util.py')
    assert 'return 1' in source.read_text()
    source.write_text(source.read_text().replace('return 1','return 2'))
    if '"unchanged"' in text:source.write_text('def value():\n    return 1\n')
    elif '"escape"' in text:Path('unassigned.md').write_text('unassigned')
    elif '"link"' in text:Path('lib/linked.py').symlink_to('util.py')
    elif '"delete"' in text:source.unlink()
    elif '"secret"' in text:Path('lib/.env').write_text('secret')
    elif '"address"' in text:source.write_text('::1')
    elif '"large"' in text:Path('lib/big.md').write_text(''.join('line %s\n'%i for i in range(5000)))
    else:
        test=Path('test_value.py') if 'test_value.py' in text else Path('lib/test_value.py')
        test.write_text("from lib.util import value\nassert value()==2\n")
        subprocess.run([sys.executable,'-B','-c',test.read_text()],check=True)
    assert 'project_doc_max_bytes=0' in args
    assert any('bin/codex"="read"' in a for a in args)
    print(json.dumps(dict(type="thread.started",thread_id="fixture-codex")))
    if '"observe"' in text:
        print(json.dumps(dict(type="item.started",item=dict(type="command_execution",command="python3 -m pytest private-detail"))),flush=True)
        time.sleep(.75)
    print(json.dumps(dict(type="item.completed",item=dict(type='command_execution'))))
    print(json.dumps(dict(type="item.completed",item=dict(type='agent_message',text='test '+ticket))))
    if '"interrupted"' not in text:print(json.dumps(dict(type="turn.completed")))
else:
    assert '--sandbox' in args and 'accept-edits' in args and 'auto' not in args
    if shared:
        same='"identical"' in text
        Path('lib/util.py').write_text('def value():\n    return %d\n'%(2 if same else 3))
        Path('lib/test_value.py').write_text('from lib.util import value\nassert value()==%d\n'%(2 if same else 3))
    else:
        assert not Path('lib').exists()
        f=next(Path.cwd().rglob('draft.md'))
        assert f.read_text()=='Draft only.\n'
        f.write_text('Reviewed.\n')
    print('CLI ready')
    row=dict(conversation_id='fixture-gemini',response='Edited '+ticket)
    if '"observe"' in text:
        assert args[args.index('--output-format')+1]=='stream-json'
        for name in ['view_file','write_to_file']:
            step=dict(state='ACTIVE',step_type='tool',tool_name=name,text_delta='private-detail')
            print(json.dumps(dict(event='step_update',step_update=step)),flush=True)
            time.sleep(.65)
        print(json.dumps(dict(event='result',result=row)))
    else:
        print(json.dumps(row))
