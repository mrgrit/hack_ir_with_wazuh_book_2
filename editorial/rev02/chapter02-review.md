# REV02 2장 검토 기록

저자용 기록이다. 본문과 캡션에는 넣지 않는다. 시각은 UTC, 이벤트 뷰어 값은 KST.

## 기준

- xOC Range Core 릴리스 `xocrange-core-20261206-dcfb9f6`. 공격 단말 이미지에 xfreerdp3 3.33.1, xvfb-run, hydra 9.6.
- 측정 값과 실행 순서는 `chapter02-measure.md`, 결정 사항은 `chapter02-plan.md`에 있다.
- 원고 생성 `tools/rev02/write_chapter02_rev02.py`, 화면 순서 `tools/rev02/chapter02_screens.py`, 도식 `diagrams_rev02.chapter02()`.
- DOCX `manuscript/REV02/volume02-chapter02.docx`. Word 쪽수 38, PDF 렌더 43쪽. 화면 13장.

## 측정 실행

| 실행 | 시각 | 쓰인 곳 |
|---|---|---|
| 계정·잠금 정책 준비 | 07:02 | 2.2 출력, 경보 60109·60179, 4739 |
| 터널(첫 번째) | 08:14:01 | 2.3, 2.8 시간표 5715 |
| 실습 31 | 08:15:28–30 | 2.4 |
| 실습 32 | 08:16:12–16 | 2.5 |
| 실습 33 | 08:17:25–35 | 2.6, 60204·60115 |
| 터널 다시 열기 | 08:42:14 | 2.3 IPS 메모, 2.8 시간표 |
| 실습 34 | 08:47:19–57 | 2.7 |
| 원상복구 | 08:49 | 2.9 |

## 실습 34 실패 기록

- 첫 시도: xfreerdp3가 암호 프롬프트 전에 SIGTTOU로 멈춤. `timeout --foreground`로 해결하고 닫힌 포트로 재현 확인.
- 두 번째 시도: 실습 33 뒤 약 17분 쉰 터널이 응답 없음. IPS(Suricata) `flow-timeouts.tcp.established: 600`. `ServerAliveInterval=30`을 C02-05에 넣었다. IPS 시간 제한 조정은 Core 개선 후보로 소유자 판단에 남김.
- 세 번째 시도: victim 암호 불일치 4625 두 건(기록 2385·2387, 0xc000006a). noVNC 입력 경로의 Shift 누락으로 추정. Set-LocalUser로 다시 지정(08:46:27, 4738 → 60110). 본문 2.2 "결과가 다를 때"에 같은 증상과 조치를 넣었다.
- 본문 2.6~2.7의 기록 번호(2374~2379, 2391·2403·2406·2407)는 이 측정 한 벌이다.

## 화면 촬영 방법

- 이벤트 뷰어: Core VM의 QEMU 모니터로 키 입력(`~/wtf`), 마우스는 Playwright(headless Edge)로 noVNC 캔버스를 조작. 1280×752로 잘라 `assets/screens/rev02/chapter02/`.
- noVNC에 Playwright로 글자를 치면 Shift가 빠진다(XML 질의가 깨짐). 글자는 `~/wtf`로만 입력.
- QEMU 모니터 `mouse_move`와 5900 VNC는 포인터를 움직이지 못했다.
- Discover: Playwright, `xoc_browser.new_context`. `data.win.*` 필드는 색인 패턴 목록에 없어 열로 추가되지 않는다. 펼친 문서를 잘라 화면 2-5로 썼다.
- Discover 화면 2-8·2-12·2-13은 2026-12-06 18:30경(KST) 다시 촬영. 같은 탭에서 해시만 바꾸면 검색식이 바뀌지 않으므로 화면마다 새 탭을 연다. 펼침 단추 선택자가 왼쪽 위 메뉴 단추(Toggle primary navigation)를 먼저 잡으므로 제외했다.
- 화면 2-13에는 본문 시간표에 없는 5762(17:41, 끊긴 첫 터널)와 암호 불일치 60122 두 건(17:42·17:44)이 보인다. 본문에서 설명했다.
- 화면에 학생 계정 비밀번호가 없음을 확인.

## 촬영 중 사고

- Bash printf가 eventvwr 경로의 역슬래시를 바꿔 이벤트 뷰어가 Wcmsvc 노드로 한 번 열렸다. 닫고 파일로 다시 입력. 기록 변화 없음.

## 원칙 반영 점검

- 한 줄에 명령 하나. C02-05의 `ssh`는 역슬래시로 줄을 나눈 한 명령이다.
- GUI 우선: 4625·4740·4624를 이벤트 뷰어로 먼저 읽고 PowerShell(C02-09)을 두 번째로 둔다.
- 제목은 명사형. 확인 문제와 "먼저 예측" 상자만 의문형.
- 4740이 기록 번호로 먼저인 이유를 추측해 설명한 문장을 지우고 측정 사실만 남겼다.
- 60204 설명은 규칙 정의(frequency 8)로 바꿨다.
- 상호 참조(C02-xx, 2.8·2.9)를 생성 후 번호와 대조했다.

## 아카데미 강의

- xocrange `contents/academy/windows-intrusion-detection/` 강좌 0.2.0. 원고 커밋 76a3fd1 기준.
- 2장 차시 4개: win-rdp-path(2장 머리·2.1~2.3, 강의 41~48쪽), win-logon-failure(2.4~2.5, 49~57쪽), win-account-lockout(2.6, 58~61쪽), win-remote-logon(2.7~2.9·정리, 62~72쪽). 미션 8개.
- 강의 페이지 내용은 `contents/scripts/book2_chapter02.py`. 미션 쪽은 차시 안 순서로 적고 1장 쪽 수만큼 더한다.
- Core 강좌 검사(`academy_content.catalog`) 통과(72쪽, 8차시, 15미션). Windows 작업 PC에서는 Defender가 격리한 case-07 파일 때문에 전체 검사를 못 해 이 강좌만 복사해 검사했다.
- xocrange main `3f0692a`로 릴리스 `xocrange-core-20261206-3f0692a`를 만들어 소유자 시험 Core에 `xoc update --source`로 설치. 브라우저로 2장 32쪽을 모두 넘겨 깨진 그림 0. 대장 `44495f0`.

## 남은 일

- 삽화 없음.
- 2장 영상.
