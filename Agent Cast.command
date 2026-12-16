#!/bin/zsh
set -eu
cd "${0:A:h}"
print 'Agent Cast  ·  Cage Claude + Mac Codex + Gemini'
print '直接输入任务即可咨询两家，输入 /demo 运行样例。'
print '输入 /work 加空格和需求，让 Codex 在新目录里写代码。'
print '只发送可提供给三家的脱敏文本。每轮独立，不读取当前科研项目。'
print ''
IFS= read -r 'task?任务 > ' || exit 1
case "$task" in
  /demo) exec /usr/bin/python3 -B team.py --demo ;;
  '/work '*) print -r -- "${task#/work }" | /usr/bin/python3 -B team.py --work ;;
  ''|/work) print '未提供任务，没有调用模型。' ;;
  *) print -r -- "$task" | /usr/bin/python3 -B team.py ;;
esac
