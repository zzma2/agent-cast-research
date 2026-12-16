"""Fake Codex/Antigravity for offline native copy integration tests."""
import json, re, sys
from pathlib import Path

codex=sys.argv[1]=='codex'
text=sys.stdin.read() if codex else sys.argv[sys.argv.index('-p')+1]
assert 'Never share' not in text and str(Path.cwd()) not in text
assert ('Draft only.' in text)!=codex
assert ('return 1' in text)==codex
ticket=re.search('回执 ([0-9a-f]{8})',text)[1]
edits=([dict(path='lib/util.py',old='return 1',new='return 2'),
        dict(path='test_value.py',old='',new='from lib.util import value\nassert value()==2\n')] if codex
       else [dict(path='draft.md',old='Draft only.',new='Reviewed.')])
reply=json.dumps(dict(receipt=ticket,edits=edits))
if codex:
    assert 'sandbox_mode="read-only"' in sys.argv
    print('sandbox: read-only',file=sys.stderr)
    print('session id: offline-codex',file=sys.stderr)
    print(reply)
else:
    print(json.dumps(dict(conversation_id='offline-gemini',response=reply)))
