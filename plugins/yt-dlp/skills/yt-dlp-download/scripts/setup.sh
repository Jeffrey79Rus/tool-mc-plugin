#!/usr/bin/env bash
# yt-dlp 실행 환경 준비 (macOS·Linux). 이미 준비돼 있으면 아무것도 하지 않는다.
# 결과: 마지막 줄 "준비됨: <python 경로>" 의 python으로 download.py를 실행한다
set -euo pipefail
YTDLP_VENV="${YTDLP_VENV:-$HOME/.cache/yt-dlp-skill/venv}"

if ! command -v ffmpeg >/dev/null 2>&1; then
  echo "ffmpeg 없음 — 음성 추출·포맷 합치기에 필요. macOS: brew install ffmpeg / Ubuntu: sudo apt-get install -y ffmpeg" >&2
fi

# 유튜브는 JavaScript 실행기(Deno 또는 Node.js)와 yt-dlp의 추가 부품(yt_dlp_ejs)이 모두 있어야 받아진다
if ! command -v deno >/dev/null 2>&1 && ! command -v node >/dev/null 2>&1; then
  echo "Deno·Node.js 없음 — 유튜브에서 403 오류가 날 수 있다. Node.js(https://nodejs.org) 또는 Deno(https://deno.com) 설치 필요" >&2
fi
CHECK="import yt_dlp, yt_dlp_ejs"

# 시스템 Python에 이미 설치돼 있으면(클라우드 환경 설정 스크립트 등) 그대로 쓴다
for SYS_PY in python3 python; do
  if command -v "$SYS_PY" >/dev/null 2>&1 && "$SYS_PY" -c "$CHECK" 2>/dev/null; then
    echo "준비됨: $(command -v "$SYS_PY")"
    exit 0
  fi
done

if [ -x "$YTDLP_VENV/bin/python" ] && "$YTDLP_VENV/bin/python" -c "$CHECK" 2>/dev/null; then
  echo "준비됨: $YTDLP_VENV/bin/python"
  exit 0
fi

PY="$(command -v python3 || command -v python)"
"$PY" -m venv "$YTDLP_VENV"
"$YTDLP_VENV/bin/pip" install -q --upgrade "yt-dlp[default]"
"$YTDLP_VENV/bin/python" -c "$CHECK; print('yt-dlp', yt_dlp.version.__version__)"
echo "준비됨: $YTDLP_VENV/bin/python"
