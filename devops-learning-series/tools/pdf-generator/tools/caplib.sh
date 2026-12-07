#!/usr/bin/env bash
# Capture helpers for the runbook PDFs.
#   begin <name>        start a terminal capture -> captures/<name>.txt
#   run "<command>"     run it in THIS shell (cd persists) and record "$ command" + output
#   shot <name> <url> [width] [height]   headless-browser screenshot -> captures/<name>.png
#
# The commands run in a lab folder that mirrors C:\Sunil\devops-labs; its path is rewritten
# to /c/Sunil/devops-labs in the captured text so it matches the guides.
CAP_DIR="${CAP_DIR:?set CAP_DIR}"
LAB="${LAB:?set LAB}"
mkdir -p "$CAP_DIR"
export MSYS_NO_PATHCONV=1
EDGE="/c/Program Files (x86)/Microsoft/Edge/Application/msedge.exe"
LAB_WIN="$(cygpath -m "$LAB")"
TMPF="$CAP_DIR/.tmp_out"

begin() { CUR="$CAP_DIR/$1.txt"; : > "$CUR"; }

run() {
  printf '$ %s\n' "$1" >> "$CUR"
  { eval "$1"; } > "$TMPF" 2>&1
  sed -e 's/\x1b\[[0-9;?]*[A-Za-z]//g' -e 's/\r$//' -e 's/\r/\n/g' \
      -e "s#${LAB}#/c/Sunil/devops-labs#g" -e "s#${LAB_WIN}#C:/Sunil/devops-labs#g" \
      "$TMPF" >> "$CUR"
}

shot() {
  local name=$1 url=$2 w=${3:-1280} h=${4:-800}
  "$EDGE" --headless=new --disable-gpu --hide-scrollbars --window-size="$w,$h" \
    --virtual-time-budget=9000 --screenshot="$(cygpath -w "$CAP_DIR")\\$name.png" "$url" >/dev/null 2>&1
  echo "shot $name: $( [ -f "$CAP_DIR/$name.png" ] && echo ok || echo MISSING )"
}
