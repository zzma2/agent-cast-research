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
if 'text-' in text or 'continue-' in text and 'continue-copy' not in text:
    assert '不得使用工具' in text and '项目目录' not in text
    continued='continue-' in text
    who='codex' if codex else 'gemini'
    if '-plan' in text:assert '独立' in text and '推测' in text
    if '-check' in text:assert '核实' in text
    session='demo-'+who
    assert (session in args)==continued
    if continued:assert ('resume' if codex else '--conversation') in args
    reply=('continued' if continued else 'first')+' '+ticket
    if codex:
        assert 'sandbox_mode="read-only"' in args and 'shell_tool' in args
        print('sandbox: read-only',file=sys.stderr)
        print('session id: '+session,file=sys.stderr)
        print(reply)
    else:
        assert 'plan' in args and '--sandbox' in args
        print(json.dumps(dict(conversation_id=session,response=reply)))
    sys.exit()

if '"cli-error"' in text:sys.exit(2)
if '"depth-' in text:
    high='"depth-True"' in text or ('"depth-codex"' if codex else '"depth-gemini"') in text
    assert high==( ('model_reasoning_effort="high"' if codex else 'gemini-4-neon-high') in args)
if '"inspect-' in text or '"again-' in text or '"cross"' in text:
    assert '只读' in text and '直接编辑' not in text
    if codex:
        assert 'permissions.cast.network.enabled=false' in args
        assert not any('="write"' in a for a in args)
    else:
        assert '--sandbox' in args and 'plan' in args and 'accept-edits' not in args
        assert 'run_command(*)' in args[args.index('--settings')+1]
    if '"again-' in text or '"cross"' in text:
        assert 'lib/util.py:2' in text and 'extra.md' not in text
        if '"cross"' in text:assert 'private-note' not in text
        else:assert 'checked' in text
    if '"inspect-tamper"' in text:
        next(p for p in Path.cwd().rglob('*') if p.is_file()).write_text('tampered\n')
    if codex:
        print(json.dumps(dict(type="item.completed",item=dict(type='agent_message',text='checked '+ticket))))
        print(json.dumps(dict(type="turn.completed")))
    else:
        print(json.dumps(dict(event='result',result=dict(response='checked '+ticket))))
    sys.exit()
if '"continue-copy"' in text:
    source=Path('lib/util.py')
    assert 'return 4' in source.read_text() and 'test' in text and 'lib/util.py:2' in text
    source.write_text('def value():\n    return 5\n')
    print(json.dumps(dict(type="item.completed",item=dict(type='agent_message',text='private-note '+ticket))))
    print(json.dumps(dict(type="turn.completed")))
    sys.exit()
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
