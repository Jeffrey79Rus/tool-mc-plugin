# 외부 도구 출처와 라이선스

| 폴더·도구 | 원본 | 가져온 시점(커밋) | 라이선스 | 바꾼 점 |
|---|---|---|---|---|
| `skills/watch` | https://github.com/bradautomates/claude-video (v0.3.2) | `03ceb42f7fa2c4439aca01752118044baabffb8f` | MIT | 스킬 본문은 그대로. 세션 시작 때마다 뜨는 점검 훅과 배포용 파일은 뺌 |
| `skills/earshot`, `skills/real-sound` | https://github.com/Leonxlnx/earshot (v1.0.0) | `613c86743cc912c1dbbbf7a8c54ac472184b5b05` | MIT | 스킬 본문은 그대로. `earshot`의 설명문은 claude.ai 업로드 한도(1,024자)에 맞춰 줄임. 상시 실행 서버(MCP) 등록과 명령 두 개는 뺌 |
| OpenMontage (이 저장소에 없음) | https://github.com/calesthio/OpenMontage | `cdf36a075870201b164c1d865c00dbf7243c9ac0` | AGPL-3.0 | 설치 때 원본에서 내려받기만 함. 수정본을 배포하거나 외부 서비스로 제공하면 소스 공개 의무가 생김 |

넣지 않은 것: Agent-Reach(https://github.com/Panniantong/Agent-Reach). 로그인 없이 되는 기능은 기존 도구와 겹치고,
고유 기능(인스타그램·X·페이스북 등)은 사용자의 SNS 로그인 정보를 써야 해서 제외하기로 결정(2026-12-29).

원본을 새 버전으로 올릴 때는 위 커밋과 `skills/video-studio/scripts/setup.py`의 커밋 값을 함께 바꾼다.
