# tool-mc-plugin
[Tool] 자동화, 플러그인, 스킬

전략컨설팅 업무용 Claude 플러그인 마켓플레이스.

| 플러그인 | 스킬 | 하는 일 |
|---|---|---|
| `consulting-notes` | `consulting-notes` | 회의·인터뷰 전사본 → 미팅노트/인터뷰노트. 모든 문장을 전사 원문과 팩트체크하고, 출처(시각·화자)를 누르면 원문이 펼쳐지는 공유용 HTML 생성 |
| `whisper` | `whisper-transcribe` | 녹음 파일 → txt·srt·md·json 전사본 (faster-whisper, 한국어 포함 99개 언어) |
| `video-studio` | `video-studio`(안내), `watch`, `earshot`, `real-sound` | 영상을 장면별로 보고, 소리를 듣고 효과음을 만들고, OpenMontage로 새 영상을 제작. 기존 도구와 겹치는 기능은 담당을 하나로 정해 둠 |

두 스킬은 이어서 쓴다: 녹음 → `whisper-transcribe` → `.json` → `consulting-notes` → HTML 노트.

## 설치

### Claude Code (로컬 CLI·데스크톱)

```
/plugin marketplace add jeffrey79rus/tool-mc-plugin
/plugin install consulting-notes@tool-mc-plugin
/plugin install whisper@tool-mc-plugin
/plugin install video-studio@tool-mc-plugin
```

비공개 저장소라면 GitHub 인증(`gh auth login` 또는 git 자격 증명)이 되어 있어야 한다.

### claude.ai · Cowork · Claude Code 클라우드 (계정 전역)

`packages/` 폴더의 zip을 claude.ai에 올리면 계정에 동기화되어 웹·데스크톱·Cowork·클라우드 세션에서 쓸 수 있다.

- **플러그인으로 올리기**: `consulting-notes-plugin.zip`, `whisper-plugin.zip`, `video-studio-plugin.zip`(플러그인으로만 올린다) — 기존 플러그인(consulting-deck-suite 등)을 올린 것과 같은 메뉴에서 업로드
- **스킬로 올리기**: `consulting-notes-skill.zip`, `whisper-transcribe-skill.zip` — 설정의 스킬 메뉴에서 zip 업로드

zip은 `python tools/package.py`로 다시 만든다.

## 실행 환경 요건 (whisper)

- Python 3.10 이상, `ffmpeg`
- `faster-whisper==1.2.1`, `av==16.1.0` (av 17 이상은 호환되지 않음) — `scripts/setup.sh`가 설치
- 모델 다운로드 허용 도메인: `huggingface.co`, `*.hf.co`
- Claude Code 클라우드 환경이면 환경 설정 → 네트워크 액세스 "사용자 지정"에 위 도메인 추가, 설정 스크립트에 다음 줄을 넣으면 세션마다 자동 설치된다:
  `pip install "faster-whisper==1.2.1" "av==16.1.0"`
- claude.ai 채팅의 코드 실행 환경은 외부 접속 제한으로 모델을 받지 못할 수 있다. 받아쓰기는 Claude Code나 Cowork에서 실행한다.

## 실행 환경 요건 (video-studio)

- Python 3.10 이상, `ffmpeg`. OpenMontage는 `git`과 Node.js 22.23.4 이상도 필요
- 프로그램 본체는 플러그인에 들어 있지 않다. 처음 쓸 때 `skills/video-studio/scripts/setup.py`가 필요한 것만 설치한다 (`check | watch | earshot | openmontage | all`)
- 유튜브 링크는 PC에서 쓴다. 클라우드에서는 유튜브의 로봇 확인에 막힌다(2026-12-28 확인)
- 외부 도구의 출처·라이선스는 `plugins/video-studio/THIRD_PARTY.md`. OpenMontage(AGPL-3.0)는 이 저장소에 넣지 않고 설치 때 원본에서 받는다

## 구조

```
.claude-plugin/marketplace.json
plugins/
  consulting-notes/
    .claude-plugin/plugin.json
    skills/consulting-notes/
      SKILL.md
      scripts/build_note.py          # 팩트체크 리포트 + HTML 빌드
      assets/note_template.html      # 노트 디자인·상호작용
      references/                    # 미팅/인터뷰 작성 규칙, 스키마, 팩트체크 기준
  whisper/
    .claude-plugin/plugin.json
    skills/whisper-transcribe/
      SKILL.md
      scripts/transcribe.py, setup.sh
      references/benchmarks.md
  video-studio/
    .claude-plugin/plugin.json
    THIRD_PARTY.md
    skills/video-studio/             # 도구 선택 안내, scripts/setup.py
    skills/watch/, earshot/, real-sound/   # 외부 스킬 (MIT)
packages/                            # claude.ai 업로드용 zip
tools/package.py
```

고객 녹음·노트(note.json, 전사본)는 이 저장소에 커밋하지 않는다.
