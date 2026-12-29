#!/usr/bin/env python3
"""video-studio 도구 설치·점검 (macOS·Linux·Windows, Python 3.10+).

사용법: python setup.py check | watch | earshot | openmontage | all
- watch       : yt-dlp (영상 내려받기)와 유튜브용 JavaScript 실행기 지정. ffmpeg는 점검만 한다
- earshot     : earshot + 듣기 모델 실행 부품 (수 GB)
- openmontage : ~/video-studio/OpenMontage 에 원본을 내려받아 설치 (약 1GB)
이미 설치된 것은 건너뛴다. 관리자 권한은 쓰지 않는다.
"""
import argparse
import os
import shutil
import subprocess
import sys
from pathlib import Path

EARSHOT_SHA = "613c86743cc912c1dbbbf7a8c54ac472184b5b05"
OPENMONTAGE_SHA = "cdf36a075870201b164c1d865c00dbf7243c9ac0"
OPENMONTAGE_URL = "https://github.com/calesthio/OpenMontage.git"
HOME = Path(os.environ.get("VIDEO_STUDIO_HOME", Path.home() / "video-studio"))
WATCH_SETUP = Path(__file__).resolve().parents[2] / "watch" / "scripts" / "setup.py"
OM = HOME / "OpenMontage"
OM_PY = OM / ".venv" / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
OM_DONE = OM / ".venv" / ".video-studio-ready"


def run(cmd, **kw):
    print("+", " ".join(map(str, cmd)), flush=True)
    # Windows의 npm·npx는 .cmd 파일이라 전체 경로로 불러야 한다
    exe = shutil.which(str(cmd[0])) or str(cmd[0])
    return subprocess.run([exe, *map(str, cmd[1:])], **kw).returncode == 0


def must(cmd, **kw):
    if not run(cmd, **kw):
        sys.exit(f"설치 실패: {' '.join(map(str, cmd))}")


def uv():
    if shutil.which("uv"):
        return ["uv"]
    probe = [sys.executable, "-m", "uv", "--version"]
    if subprocess.run(probe, capture_output=True).returncode != 0:
        must([sys.executable, "-m", "pip", "install", "--user", "uv"])
    return [sys.executable, "-m", "uv"]


def tool_bin(name):
    """PATH에 없더라도 uv가 설치한 위치까지 찾는다."""
    found = shutil.which(name)
    if found:
        return found
    local = Path.home() / ".local" / "bin" / (name + (".exe" if os.name == "nt" else ""))
    return str(local) if local.exists() else None


def need_ffmpeg():
    if not (shutil.which("ffmpeg") and shutil.which("ffprobe")):
        print("ffmpeg 없음(영상 처리 필수). Windows: winget install --id Gyan.FFmpeg --exact"
              " / macOS: brew install ffmpeg / Ubuntu: sudo apt-get install -y ffmpeg")


def yt_dlp_config():
    return Path(os.environ.get("XDG_CONFIG_HOME") or Path.home() / ".config") / "yt-dlp" / "config"


def js_runtime():
    """유튜브 내려받기에 쓸 JavaScript 실행기. yt-dlp는 Deno만 자동으로 찾고 Node.js는 설정이 있어야 쓴다."""
    if shutil.which("deno"):
        return shutil.which("deno")
    config = yt_dlp_config()
    if shutil.which("node") and config.exists() and "--js-runtimes" in config.read_text(encoding="utf-8", errors="replace"):
        return shutil.which("node")
    return None


def need_js_runtime():
    if js_runtime():
        return
    if not shutil.which("node"):
        print("Deno·Node.js 없음(유튜브에서 403 오류가 날 수 있음). Node.js: https://nodejs.org 또는 Deno: https://deno.com")
        return
    # 기존 설정은 그대로 두고 한 줄만 덧붙인다
    config = yt_dlp_config()
    config.parent.mkdir(parents=True, exist_ok=True)
    old = config.read_text(encoding="utf-8") if config.exists() else ""
    config.write_text(old + ("\n" if old and not old.endswith("\n") else "") + "--js-runtimes node\n", encoding="utf-8")
    print(f"유튜브용 JavaScript 실행기로 Node.js를 지정함: {config}")


def install_watch():
    need_ffmpeg()
    if not tool_bin("yt-dlp"):
        must([*uv(), "tool", "install", "yt-dlp[default]"])
    need_js_runtime()
    # 기본값: 영상은 이 컴퓨터 안에서만 분석하고, 받아쓰기는 whisper-transcribe에 맡긴다.
    # 이미 고른 설정이 있으면 건드리지 않는다
    if not (Path.home() / ".config" / "watch" / ".env").exists():
        env = dict(os.environ)
        env["PATH"] = str(Path.home() / ".local" / "bin") + os.pathsep + env.get("PATH", "")
        for opts in (["--engine", "local"], ["--backend", "none", "--detail", "balanced"]):
            if not run([sys.executable, WATCH_SETUP, *opts], env=env):
                print("watch 기본 설정은 적용되지 않음 (첫 사용 때 다시 묻는다)")
                break


def install_earshot():
    need_ffmpeg()
    if tool_bin("earshot"):
        return
    spec = f"earshot[listen,images] @ git+https://github.com/Leonxlnx/earshot@{EARSHOT_SHA}"
    # 1순위: 용량이 작은 CPU 전용 배포처. 막혀 있으면 PyPI로 받는다
    if not run([*uv(), "tool", "install", spec]):
        must([*uv(), "tool", "install", "--no-sources", spec])


def install_openmontage():
    need_ffmpeg()
    if OM_DONE.exists():
        return
    for name in ("git", "node", "npm"):
        if not shutil.which(name):
            sys.exit(f"{name} 없음. 먼저 설치가 필요하다 (Node.js는 22.23.4 이상: https://nodejs.org)")
    if not (OM / ".git").exists():
        OM.mkdir(parents=True, exist_ok=True)
        must(["git", "init", "-q"], cwd=OM)
        must(["git", "remote", "add", "origin", OPENMONTAGE_URL], cwd=OM)
    must(["git", "fetch", "-q", "--depth", "1", "origin", OPENMONTAGE_SHA], cwd=OM)
    must(["git", "checkout", "-q", OPENMONTAGE_SHA], cwd=OM)
    if not OM_PY.exists():
        must([*uv(), "venv", "--python", "3.10", ".venv"], cwd=OM)
    must([*uv(), "pip", "install", "-q", "--python", OM_PY, "-r", "requirements.txt"], cwd=OM)
    # 원본 설치 목록에는 없지만 "링크 분석 → 새 영상" 기능에 필요한 부품
    must([*uv(), "pip", "install", "-q", "--python", OM_PY, "yt-dlp[default]", "faster-whisper==1.2.1",
          "av==16.1.0", "youtube-transcript-api", "scenedetect[opencv-headless]"], cwd=OM)
    if not run([*uv(), "pip", "install", "-q", "--python", OM_PY, "piper-tts"], cwd=OM):
        print("무료 오프라인 음성(piper) 설치는 건너뜀")
    must(["npm", "install", "--no-fund", "--no-audit"], cwd=OM / "remotion-composer")
    if not (OM / ".env").exists():
        shutil.copy(OM / ".env.example", OM / ".env")
    OM_DONE.touch()


def check():
    rows = [
        ("ffmpeg", shutil.which("ffmpeg")),
        ("yt-dlp", tool_bin("yt-dlp")),
        ("js-runtime", js_runtime()),
        ("earshot", tool_bin("earshot")),
        ("openmontage", str(OM) if OM_DONE.exists() else None),
    ]
    for name, path in rows:
        note = "" if not path or name in ("openmontage", "js-runtime") or shutil.which(name) else "  (PATH에 없음: 이 전체 경로로 실행)"
        print(f"{name:12} {'준비됨  ' + path + note if path else '없음'}")


STEPS = {"watch": install_watch, "earshot": install_earshot, "openmontage": install_openmontage}

if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("what", choices=["check", "all", *STEPS], nargs="?", default="check")
    what = ap.parse_args().what
    for name in STEPS if what == "all" else [what] if what in STEPS else []:
        STEPS[name]()
    check()
