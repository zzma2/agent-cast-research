#!/bin/zsh -f
set -eu
cd "${0:A:h}"
print 'Agent Cast  ·  Cage · Claude Code  |  Mac · Codex + Antigravity'
print '输入一条任务，或用 /work 加空格和需求让 Codex 在新目录写代码。'
print '每轮会用三家额度。只发送允许三家查看的内容，不读取当前项目。'
print ''
IFS= read -r 'task?任务 > ' || exit 1
task=${task#"${task%%[![:space:]]*}"}
args=()
case "$task" in
  '/work '*) args=(--work); task=${task#/work } ;;
  /*) print '仅支持 /work 加空格和任务。没有调用模型。'; exit 0 ;;
esac
if [[ -z "${task//[[:space:]]/}" ]]; then
    print '未提供任务，没有调用模型。'
    exit 0
fi
print -r -- "$task" | /usr/bin/python3 -I -B team.py "${args[@]}"
