#!/bin/zsh -f
set -eu
cd "${0:A:h}"
if [[ "${1:-}" != "--terminal" && -x "./三家额度.app/Contents/MacOS/CastMeter" ]]; then
    if /usr/bin/open -na "$PWD/三家额度.app" --args --handoff; then exit 0; fi
fi
exec /usr/bin/python3 -I -B handoff/project.py
