# 수집 장애와 자동 대응 복사용 입력

입력 위치와 선행 조건은 같은 번호의 본문을 따른다. 여러 명령을 일괄 실행하지 않는다.

- `C10-01.txt` — siem 컨테이너 · 셸 — Manager에 등록된 에이전트와 연결 상태를 본다.
- `C10-02.txt` — siem 컨테이너 · 셸 — 연결 끊김 판정 설정과 자동 대응 설정을 찾는다.
- `C10-03.txt` — Windows 실습 PC · 관리자 PowerShell — 에이전트가 Manager에 연락하는 간격을 본다.
- `C10-04.txt` — Windows 실습 PC · 관리자 PowerShell — 서비스가 갑자기 끝났을 때 Windows가 다시 시작하는지 본다.
- `C10-05.txt` — Windows 실습 PC · 관리자 PowerShell — Wazuh 에이전트 서비스를 멈춘다.
- `C10-06.txt` — siem 컨테이너 · 셸 — siem 컨테이너 셸에서 office-win01의 상태를 본다.
- `C10-07.txt` — Windows 실습 PC · 관리자 PowerShell — 에이전트가 멈춘 동안 감사 정책을 바꿔 보안 기록을 하나 만든다.
- `C10-08.txt` — Windows 실습 PC · 관리자 PowerShell — 에이전트를 다시 시작한다.
- `Q10-01.txt` — 독자 PC · Discover — 에이전트 중지 · 시작 경보를 찾는다.
- `Q10-02.txt` — 독자 PC · Discover — Security 기록 번호로 4046 앞뒤를 찾는다.
- `C10-09.txt` — Windows 실습 PC · 관리자 PowerShell — 감사 정책을 되돌린다.
- `C10-10.txt` — Windows 실습 PC · 관리자 PowerShell — 에이전트 프로세스를 강제로 끝내고 서비스 관리자의 기록을 본다.
- `C10-11.txt` — siem 컨테이너 · 셸 — siem 컨테이너 셸에서 상태를 본다. 1분마다 다시 실행한다.
- `Q10-03.txt` — 독자 PC · Discover — 끊김 경보를 찾는다.
- `C10-12.txt` — Windows 실습 PC · 관리자 PowerShell — 에이전트를 다시 시작한다.
- `C10-13.txt` — Core VM · ccc 터미널 — office-pc01 컨테이너의 셸로 들어간다.
- `C10-14.txt` — office-pc01 컨테이너 · 셸 — 들어오는 연결의 방화벽 규칙을 본다.
- `C10-15.txt` — 공격 단말 · student 셸 — 없는 계정 book2_nouser에 틀린 암호 열 개를 넣는다.
- `C10-16.txt` — 공격 단말 · student 셸 — SSH 포트에 TCP 연결이 되는지 본다.
- `C10-17.txt` — office-pc01 컨테이너 · 셸 — office-pc01 셸에서 방화벽 규칙과 자동 대응 실행 기록을 본다.
- `Q10-04.txt` — 독자 PC · Discover — 차단을 일으킨 SSH 경보를 찾는다.
- `C10-18.txt` — 공격 단말 · student 셸 — 차단이 풀렸는지 본다.
- `C10-19.txt` — 공격 단말 · student 셸 — 공격 단말에서 이 장에서 만든 파일을 지운다.
- `C10-20.txt` — Windows 실습 PC · 관리자 PowerShell — Windows 실습 PC의 서비스와 감사 정책을 확인한다.
- `Q10-05.txt` — 독자 PC · Discover — 이 장의 수집 장애 · 자동 대응 경보를 모두 본다.
