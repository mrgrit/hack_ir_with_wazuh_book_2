# Windows 실습 PC와 이벤트 로그 복사용 입력

입력 위치와 선행 조건은 같은 번호의 본문을 따른다. 여러 명령을 일괄 실행하지 않는다.

- `C01-01.txt` — Core VM · ccc 터미널 — Core의 버전, 설치된 모듈, 관리 서비스의 상태를 확인한다.
- `C01-02.txt` — Core VM · ccc 터미널 — Wazuh Manager 컨테이너의 셸로 들어간다.
- `C01-03.txt` — siem 컨테이너 · 셸 — Manager에 등록된 에이전트와 연결 상태를 확인한다.
- `C01-04.txt` — Core VM · ccc 터미널 — 릴리스 파일과 SHA-256 파일을 받는다.
- `C01-05.txt` — Core VM · ccc 터미널 — 받은 파일을 검증하고 풀어서 Core를 업데이트한다.
- `C01-06.txt` — 독자 PC · 관리자 PowerShell — 독자 PC의 Windows가 부팅할 때 Hyper-V 하이퍼바이저를 실행하지 않게 한다.
- `C01-07.txt` — Core VM · ccc 터미널 — Core VM에서 KVM을 쓸 수 있는지 확인한다.
- `C01-08.txt` — Core VM · ccc 터미널 — Windows 실습 PC를 설치하고 업무망에 연결한다.
- `C01-09.txt` — Core VM · ccc 터미널 — Windows 컨테이너, 네트워크, 설치 상태, 에이전트를 한 번에 확인한다.
- `C01-10.txt` — Core VM · ccc 터미널 — 설치가 끝난 Windows 실습 PC의 상태를 기록한다.
- `Q01-01.txt` — 독자 PC · Discover — Windows 실습 PC에서 온 경보만 고른다.
- `C01-11.txt` — Windows 실습 PC · 관리자 PowerShell — 컴퓨터 이름, 현재 계정, 시각, 시간대를 확인한다.
- `C01-12.txt` — Windows 실습 PC · 관리자 PowerShell — 이 책에서 읽을 다섯 채널이 켜져 있는지 확인한다.
- `C01-13.txt` — Windows 실습 PC · 관리자 PowerShell — 로그온 감사가 성공과 실패를 모두 기록하는지 확인한다.
- `C01-14.txt` — Windows 실습 PC · 관리자 PowerShell — Docker 계정의 가장 최근 로그온 기록 한 건을 읽는다.
- `C01-15.txt` — Windows 실습 PC · 관리자 PowerShell — 같은 기록의 원본 XML을 읽는다.
- `C01-16.txt` — Windows 실습 PC · 관리자 PowerShell — whoami.exe가 실행된 가장 최근 기록을 읽는다.
- `C01-17.txt` — Windows 실습 PC · 관리자 PowerShell — Sysmon 기록의 두 프로세스 ID를 비교한다.
- `C01-18.txt` — Windows 실습 PC · 관리자 PowerShell — Wazuh 에이전트와 Sysmon 서비스의 상태를 확인한다.
- `C01-19.txt` — Windows 실습 PC · 관리자 PowerShell — Security 채널을 읽는 설정을 확인한다.
- `C01-20.txt` — Windows 실습 PC · 관리자 PowerShell — 설치 스크립트가 추가한 채널 세 개를 확인한다.
- `C01-21.txt` — Windows 실습 PC · 관리자 PowerShell — 에이전트의 Manager 연결 기록과 오류 줄을 찾는다.
- `Q01-02.txt` — 독자 PC · Discover — Sysmon 기록 11928이 경보로 들어왔는지 찾는다.
- `C01-22.txt` — siem 컨테이너 · 셸 — Manager가 받은 기록 중 기록 번호 11928을 찾는다.
- `Q01-03.txt` — 독자 PC · Discover — Defender 설정 변경 경보를 찾는다.
- `C01-23.txt` — Core VM · ccc 터미널 — 스냅샷을 만들기 위해 Core VM을 정상 종료한다.
- `C01-24.txt` — Core VM · ccc 터미널 — 스냅샷을 만들고 Core VM을 다시 켠 뒤 Windows 실습 PC가 돌아왔는지 확인한다.
