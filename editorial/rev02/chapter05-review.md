# REV02 5장 검토 메모

- 원고 생성 `tools/rev02/write_chapter05_rev02.py`, 화면 순서 `tools/rev02/chapter05_screens.py`, 도식 `diagrams_rev02.chapter05()`.
- DOCX `manuscript/REV02/volume02-chapter05.docx`. Word 쪽수 39, PDF 렌더 46쪽. 화면 15장, 도식 4장, 명령 23개(C05), Discover 검색 7개(Q05).
- 실측 근거는 `chapter05-measure.md`. Core 릴리스 xocrange-core-20261206-d10e5a1. 5장을 위해 Core를 바꾸지 않았다.
- 독자용 조회 명령 C05-08 · 09 · 11 · 13 · 20은 00:28에 같은 창에서 다시 실행해 결과를 확인했다. C05-13 자신이 4104 Warning(1733)으로 남는 것도 확인했다.
- archives의 4104 1678(level 3, severityValue WARNING, rule 없음)은 00:30에 siem 컨테이너에서 확인했다.

## REV01 대비

- AMSI 문자열 → VirtualAlloc 문자열. Defender를 끄지 않는다.
- regsvr32 · mshta · rundll32 · bitsadmin 이름 검색을 뺐다. 재현하지 않은 동작은 쓰지 않는다.
- 다운로드 URL은 8080. web 서버 접근 로그(31101)와 Sysmon 3의 주소 차이(172.30.70.2 · 10.20.70.10)를 더했다.
- WINWORD.EXE 부모 · 자식을 ProcessGuid로 잇는 실습을 실제 실행 파일로 재현했다(csc 컴파일).

## 원칙 반영 점검

- 한 줄에 명령 하나. 여러 줄은 파이프나 here-string으로 이은 한 명령이다. 긴 powershell.exe 명령은 "한 줄로 입력한다"고 적었다.
- GUI 우선: Sysmon 1 · 4104를 이벤트 뷰어로 먼저 읽고 Get-WinEvent를 두 번째로 둔다.
- Sysmon 이벤트 뷰어 아래 머리글의 User(SYSTEM)는 Sysmon 서비스 계정이라고 밝혔다(5.2 표).
- Q05-07에서 91837을 뺀 이유(측정 도구의 iex)를 본문에 밝혔다.
- 원상복구 뒤 센서 · Defender · 실행 정책이 기준값과 같음을 확인했다.

## 남은 일

- Defender가 실제로 탐지 · 격리하는 사례(1116 · 1117)는 재현하지 않았다. 실습 문구로는 탐지되지 않는다.
