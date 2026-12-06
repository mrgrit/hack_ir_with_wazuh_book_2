# 로그온 실패와 원격 접속 복사용 입력

입력 위치와 선행 조건은 같은 번호의 본문을 따른다. 여러 명령을 일괄 실행하지 않는다.

- `C02-01.txt` — Windows 실습 PC · 관리자 PowerShell — 잠금 정책과 로그온 감사 정책의 현재 값을 기록한다.
- `C02-02.txt` — Windows 실습 PC · 관리자 PowerShell — 실습 계정 victim을 만들고 원격 데스크톱 사용 권한을 준다.
- `C02-03.txt` — Windows 실습 PC · 관리자 PowerShell — 계정 잠금 정책을 5회·1분·1분으로 바꾼다.
- `C02-04.txt` — 공격 단말 · student 셸 — 이 장의 목록 파일을 둘 작업 디렉터리를 만든다.
- `C02-05.txt` — 공격 단말 · student 셸 — office-pc01을 거쳐 Windows 실습 PC의 3389번으로 가는 터널을 연다.
- `C02-06.txt` — 공격 단말 · student 셸 — 터널의 입구가 열렸는지 확인한다.
- `C02-07.txt` — 공격 단말 · student 셸 — 틀린 암호 두 개를 목록 파일로 만든다.
- `C02-08.txt` — 공격 단말 · student 셸 — 터널을 거쳐 victim 계정에 RDP 인증을 두 번 시도한다.
- `C02-09.txt` — Windows 실습 PC · 관리자 PowerShell — 최근 30분의 4625에서 계정·SubStatus·유형·출발지만 표로 뽑는다.
- `Q02-01.txt` — 독자 PC · Discover — Windows 실습 PC의 4625 경보를 찾는다.
- `C02-10.txt` — 공격 단말 · student 셸 — 없는 계정 이름 세 개를 목록 파일로 만든다.
- `C02-11.txt` — 공격 단말 · student 셸 — 계정 이름 목록과 암호 하나로 RDP 인증을 시도한다.
- `Q02-02.txt` — 독자 PC · Discover — 없는 계정으로 시도한 4625만 고른다.
- `C02-12.txt` — 공격 단말 · student 셸 — victim에 틀린 암호 다섯 개를 넣어 잠금 기준에 닿게 한다.
- `C02-13.txt` — Windows 실습 PC · 관리자 PowerShell — victim이 잠겼는지 확인한다.
- `Q02-03.txt` — 독자 PC · Discover — 잠금과 연속 실패 경보만 고른다.
- `C02-14.txt` — 공격 단말 · student 셸 — victim으로 RDP 세션을 90초 동안 연다.
- `C02-15.txt` — Windows 실습 PC · 관리자 PowerShell — 현재 세션과 원격 세션 관리자의 기록을 확인한다.
- `Q02-04.txt` — 독자 PC · Discover — 원격 대화형 로그온 경보만 고른다.
- `Q02-05.txt` — 독자 PC · Discover — office-pc01의 SSH 로그인과 Windows의 victim 기록을 한 목록에서 본다.
- `C02-16.txt` — 공격 단말 · student 셸 — 백그라운드로 보낸 터널의 프로세스 ID를 찾는다.
- `C02-17.txt` — 공격 단말 · student 셸 — 터널을 닫는다.
- `C02-18.txt` — 공격 단말 · student 셸 — 목록 파일과 작업 디렉터리를 지운다.
- `C02-19.txt` — 공격 단말 · student 셸 — xfreerdp3가 저장한 인증서와 SSH가 저장한 호스트 키를 지운다.
- `C02-20.txt` — Windows 실습 PC · 관리자 PowerShell — 잠금 정책을 C02-01에서 기록한 값으로 되돌린다.
