# REV02 4장 검토 메모

- 원고 생성 `tools/rev02/write_chapter04_rev02.py`, 화면 순서 `tools/rev02/chapter04_screens.py`, 도식 `diagrams_rev02.chapter04()`.
- DOCX `manuscript/REV02/volume02-chapter04.docx`. Word 쪽수 37, PDF 렌더 44쪽. 화면 15장, 도식 3장, 명령 25개(C04), Discover 검색 6개(Q04).
- 실측 근거는 `chapter04-measure.md`. Core 릴리스 xocrange-core-20261206-36d6347. 4장을 위해 Core를 바꾸지 않았다.

## REV01 대비

- osquery 절을 PowerShell 현재 상태 조회로 바꿨다. Core의 Windows에는 osquery가 없고 에이전트 모듈도 꺼져 있다.
- 감사 정책 두 하위 범주(0CCE9211 · 0CCE9227)를 실습 동안만 켰다. 기본값에서는 4697 · 4698이 남지 않는다.
- wazuh-archives-* 검색(REV01 Q04-02~05)은 쓰지 않는다. 4697 · 4699는 경보가 없어 Manager archives.json에서 찾는다.
- 92205 · 92041을 "수준보다 필드" 사례로 더했다.

## 원칙 반영 점검

- 한 줄에 명령 하나. 여러 줄 명령은 파이프 · 백틱 · 역슬래시로 이은 한 명령이다. 긴 sc.exe · schtasks.exe · reg.exe 명령은 "한 줄로 입력한다"고 적었다.
- GUI 우선: 7045 · 4697 · 4698 · Sysmon 1 · Sysmon 13을 이벤트 뷰어로 먼저 읽고 PowerShell을 두 번째로 둔다.
- 이벤트 뷰어 화면의 Custom Views 항목은 저자의 촬영용 보기라고 본문에 밝혔다(4.2).
- 감사 정책 · Defender · 센서는 4.6에서 기준값과 같음을 확인했다.

## 남은 일

- 서비스 시작 실패(7000 · 7009)와 로그온 뒤 Run 값 실행은 재현하지 않았다. 필요하면 실습 PC 로그오프 · 재로그온 촬영을 더한다.
