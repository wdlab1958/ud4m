# ud4m.com — AI Platform 섹션

ud4m.com(WordPress · Uncode 테마)의 헤더 · 푸터 · 테마 CSS를 그대로 쓰는 정적 페이지.

| 경로 | 내용 |
|---|---|
| `index.html` | 홈 (Top Menu에 AI Platform 추가된 미리보기용 사본) |
| `ai-platform/` | AI Platform 개요 |
| `ai-platform/patentforge/` | PatentForge |
| `ai-platform/patentforge-on-premise/` | PatentForge On-Premise |
| `ai-platform/assets/` | 보조 CSS · 화면 이미지 |
| `tools/build.py` | 페이지 생성기 (본문 문구는 이 파일에서 수정) |

## 미리보기
    python3 -m http.server 8765      # http://localhost:8765/ai-platform/

## 수정 후 재생성
    python3 tools/build.py

## 운영 사이트 반영
1. `ai-platform/` 폴더를 웹 루트에 업로드 → `https://ud4m.com/ai-platform/`
2. WordPress 관리자 > 외모 > 메뉴 > `new_menu` 에 사용자 정의 링크
   (URL `/ai-platform/`, 이름 `AI Platform`)를 Project 다음에 추가
   — 이렇게 해야 About us · Project · News · Contact 페이지 메뉴에도 나타난다.
   `index.html` 은 미리보기용이므로 운영 서버에 올리지 않는다.
