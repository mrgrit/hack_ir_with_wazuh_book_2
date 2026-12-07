# REV02 1장 검토 기록

저자용 기록이다. 본문과 캡션에는 넣지 않는다. 시각은 UTC.

## 기준

- xOC Range Core 커밋 6625b74 (`rev02_common.CORE_COMMIT`). 설치본 source_digest가 릴리스 RELEASE.json과 같음을 Core에서 확인했다.
- 릴리스 파일: `mrgrit/hack_ir_release` 릴리스 `core-20261205-6625b74`, `xocrange-core-20261205-6625b74.tar.gz`(17,791,354바이트), SHA-256 `f7fe7ea6…66773`.
- 집필 원칙: `mrgrit/mrgrit_skills` technical-book-writing/SKILL.md (2026-12-06 반영).

## 측정 실행

| 실행 | 시각 | 쓰인 곳 |
|---|---|---|
| Windows 새 설치 (`sudo xoc windows install`) | 2026-12-05 13:09–13:38 | 1.4 출력, 1.5 첫 경보 98건(13:38–14:13) |
| Windows 컨테이너 종료·시작 시험 | 15:02 (docker stop 9.4초, 에이전트 재연결 약 30초) | 1.10 |
| PowerShell 출력 C01-11~C01-21 | 21:31–21:37 | 1.6~1.8 본문·화면 |
| 이벤트 뷰어 화면 | 21:47–21:57 | 1.7 화면 |
| Manager archives·alerts, Discover | 21:40–22:10 | 1.9 |

첫 측정(14:28–14:34, 4624 기록 726·Sysmon 6003)은 15:02 재시작 이후 값(4624 기록 1053·Sysmon 11928)으로 모두 바꿨다. 본문 값은 두 번째 측정 한 벌로 맞췄다.

## 1.9 '보이지 않는 것' 근거

- 재시작 전후 archives에 없는 구간: Security 981~1113, Sysmon 7130~7800.
- Security 980(4647, 15:02:17.73Z)이 종료 전 마지막, 1114(5024, 15:03:00.06Z)가 재연결 후 첫 기록.
- 4624 기록 1053(15:02:46.16Z, Docker 자동 로그온, 유형 2)은 이 구간에 있어 archives에 없다. 처음 설치 때의 4624 기록 726도 같은 이유로 없었다.
- 재연결 후 첫 기록: Sysmon 7801(15:02:58.30Z, 받은 시각 15:03:00.28Z). ossec.log의 Connected 줄은 00:02:59 KST.
- 이전 검토 메모의 "1053이 archives에 있다"는 다른 설치의 Security 5379(기록 번호 1053)를 잘못 본 것이다. 채널·이벤트 ID까지 맞춰 다시 확인했다.

## 1.9 Discover 확인

- `agent.name: "office-win01" and data.win.system.eventRecordID: "11928"` → No Results.
- 같은 식에 259 → 3건(같은 번호의 다른 채널 기록 포함). 검색식 자체는 동작한다.
- 62154: 24시간 33건. 맨 위 경보는 Defender 5007, eventRecordID 259, systemTime 15:03:20.12Z, timestamp 15:03:24.516Z.

## 화면 촬영 방법

- Windows 화면: Core VM의 QEMU 모니터로 키 입력(`~/wt`, `~/wtf`)과 화면 저장(`~/wshot.sh`). 이벤트 뷰어는 Playwright(headless Edge)로 noVNC 탭(Core → 실습 환경 → Windows 화면 열기)을 열고 마우스 좌표로 조작했다. 1280×800 화면을 지면에 맞게 잘라 `assets/screens/rev02/chapter01/`에 두었다.
- Core·Discover 화면: Playwright, 1280×800, 배율 1.5.
- 실습 환경 화면 전체에는 학생 계정 비밀번호가 보인다. 해당 촬영본은 바로 지웠고, Windows 실습 PC 카드만 잘라 촬영했다(비밀번호·계정 문자열이 없는지 검사).
- 화면 번호는 `tools/rev02/chapter01_screens.py`의 ORDER 순서로 매긴다.

## 촬영 중 사고와 원상복구

- 21:51:15경 필터를 건 Sysmon/Operational에서 Find를 누르려다 바로 위의 Disable Log를 눌러 채널 기록이 멈췄다. 필터 상태에서는 Actions 창 항목이 한 칸씩 내려간다(Clear Filter·Properties·Disable Log·Find 순).
- 21:52:3x `wevtutil.exe set-log Microsoft-Windows-Sysmon/Operational /enabled:true`로 다시 켰다. IsEnabled True, 이후 Sysmon 기록(21:53:16Z)이 Manager에 도착함을 확인했다.
- 영향: 약 21:51:15~21:52:35 사이 Sysmon 기록 공백. 본문에 쓴 기록(11928, 21:32)과 무관하다.
- 본문 1.7에 Find 바로 위의 Disable Log를 누르지 않도록 행동 문장을 넣었다.
- 촬영용으로 만든 사용자 지정 보기 두 개는 지웠고, 필터를 지운 뒤 이벤트 뷰어를 닫았다.

## 원칙 반영 점검

- 한 줄에 명령 하나: C01-04의 `mkdir … && cd …`를 두 줄로 나눴다.
- 컨테이너 작업: C01-22는 C01-02로 siem 컨테이너에 들어간 뒤 실행하고 `exit`로 나온다. 일회성 `docker exec`를 없앴다.
- GUI 우선: 4624·Sysmon 1을 이벤트 뷰어(필터 → XML 탭 → Find → General → Details)로 먼저 찾고 PowerShell을 두 번째 방법으로 두었다.
- 추상적 주의문("보장은 아니다", "경보가 없다고 수집되지 않은 것은 아니다")을 확인 행동으로 바꿨다.
- "되돌리기" → "원상복구"(1.3 하이퍼바이저, 1.10 스냅샷).
- 캡션에서 결과·제작 설명을 빼고 대상만 남겼다(화면 1-1, 규칙 62154 화면).
- 정규표현식의 파이프와 PowerShell 파이프를 C01-21에서 구분해 설명했다.
- 의문형 제목을 명사형으로 바꿨다(2026-12-06 소유자 지적): 1.2 "Windows 실습 PC는 어디에 놓이는가" → "xOC Range에서 Windows 실습 PC의 위치", 머리말 소제목 "누구를 위한 책인가" → "대상 독자", 1.2 표 머리글 "어디에서 보이는가" → "확인하는 곳". 확인 문제와 도식 1-6의 판단 칸은 의문형으로 둔다. 같은 규칙을 SKILL.md 3절 7항에 추가했다.

## 아카데미 강의

- xocrange `contents/academy/windows-intrusion-detection/` (강좌 0.1.0). 원고 커밋 6c0ccdd 기준.
- 차시 4개: win-practice-pc(1.1~1.5, 강의 1~11쪽), win-event-record(1.6~1.7, 12~26쪽), win-agent-channels(1.8, 27~31쪽), win-raw-vs-alert(1.9~1.10·정리, 32~40쪽). 기록 미션 7개, 그림 41개.
- 강의 페이지 내용은 `contents/scripts/book2_chapter01.py`, 생성은 `course-from-book2.py`. 명령·검색식은 원고의 같은 번호 블록을 가져온다.
- Core의 강좌 검사(`academy_content.catalog`) 통과. Core 렌더러(academy.js·academy.css)로 40쪽과 해설을 그려 깨진 그림이 없음을 확인.
- 2026-12-06 Core(192.168.0.37) 반영: 6625b74에 아카데미 변경 65개 파일만 더한 커밋 객체 177a9af(브랜치 없음)로 릴리스 파일을 만들어 `sudo xoc update --source`로 설치. status installed, 설치본 12e6468d…, xocrange-core·collector active, office-win01 Active. 아카데미 API에 강좌 2개(windows-intrusion-detection 4차시·7미션·40쪽), 카탈로그 25개. 강좌·차시 화면에서 확인.
- 같은 날 강좌 머리 그림을 강좌별로 바꿈: course.json `banner`(검색식 Q01-01·Q01-03, 카드 표시 WINDOWS), 공방전이 없는 강좌는 7F 칸을 숨김. 커밋 객체 dbc2d23(6625b74 + 66개 파일)로 다시 업데이트, 설치본 920d1212…, 에이전트 3개 Active. 1권 강좌의 머리 그림은 그대로임을 확인.
- 같은 날 아카데미 변경을 xocrange main에 올림(`ba83da1`, 단위·브라우저 테스트 미실행). main 커밋으로 만든 표준 릴리스 `xocrange-core-20261206-ba83da1`로 Core를 다시 업데이트. `xoc --version`과 화면 왼쪽 위에 이 릴리스 이름이 보이고, 에이전트 3개 Active, 카탈로그 25개, 2권 강좌 카드 WINDOWS. 이 릴리스에는 다른 세션이 main에 올린 릴리스 이름 표시(1cfe155)도 들어 있다. 대장: xocrange `docs/development/CORE-STANDARD.md`.

## 남은 일

- 삽화(픽셀 화풍)는 아직 없다.
- 부록 A·B 미작성. 본문은 부록 B를 가리킨다.
