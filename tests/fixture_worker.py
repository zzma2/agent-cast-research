"""Offline stand-in for the two external CLIs in the integration test only."""
import json
import os
import re
import sys
from pathlib import Path

assert os.environ.get('AGENT_CAST_TEXT_ONLY')=='1'
codex=sys.argv[1]=='codex'
text=sys.stdin.read() if codex else sys.argv[sys.argv.index('-p')+1]
assert '虚构数据' in text and str(Path.cwd()) not in text
assert ('核对均值' in text)==codex and ('复核缺失值' in text)!=codex
ticket=re.search('回执 ([0-9a-f]{8})',text)[1]
if codex:
    assert 'sandbox_mode="read-only"' in sys.argv
    print('sandbox: read-only',file=sys.stderr)
    print('session id: demo-codex',file=sys.stderr)
    print('样本量 3，均值 0.5667 '+ticket)
else:
    print(json.dumps(dict(conversation_id='demo-gemini',response='排除空值，保留零 '+ticket)))
