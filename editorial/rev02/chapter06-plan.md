# REV02 6장 계획 — 자격증명 접근과 외부 통신

## REV01에서 바꾼 것

- REV01 6장은 원전의 ProcDump · Mimikatz 사례와 osquery 접근을 비교했다. REV02는 덤프 도구를 쓰지 않는다. lsass.exe의 시작 시각만 읽어 Sysmon 10을 만들고, 보호(PPL)가 거부한 접근은 기록이 없다는 실측을 중심에 둔다.
- 측정 중 Add-Type(OpenProcess)은 csc 컴파일로 92213(15) 세 건을 냈다. 독자 명령에서는 빼고 Get-Process 속성(StartTime · Path · Handle)으로 같은 구분을 보인다. 권한별 결과(0x1000 · 0x1410 · 0x1fffff)는 도식 6-2로 보인다.
- REV01의 "반복 연결"과 "DNS" 절은 유지한다. 웹 요청은 Invoke-WebRequest 세 번(2초 간격, 200). web 서버 쪽은 Apache 200이 경보가 아니므로 ModSecurity 119671(숫자 IP Host)의 remote_port로 잇는다. 접근 로그는 archives에서 찾는다.
- DNS는 office-pc(성공)와 book2-ch06.invalid(9002). 같은 프로세스의 같은 이름은 Sysmon 22가 다시 남지 않는다는 실측을 상자로 넣는다.

## 절 구성

| 절 | 내용 | 명령 · 검색 | 화면 · 도식 |
|---|---|---|---|
| 6.1 | 기준값, Sysmon 필터 세 개, DNS 서버, $start | C06-01~03 | 도식 6-1 |
| 6.2 | RunAsPPL, Wininit 12 | C06-04~05 | 화면 6-1 |
| 6.3 | 평소 Sysmon 10, Get-Process lsass, Sysmon 10 24189, 권한별 결과, 91815, 경보 없음, archives | C06-06~09, Q06-01~02 | 화면 6-2~6-5, 도식 6-2 |
| 6.4 | 웹 요청 세 번, Sysmon 3 세 건, 비컨 판단 기준, 119671 remote_port, 접근 로그 | C06-10~12, Q06-03 | 화면 6-6~6-8, 도식 6-3 |
| 6.5 | DNS 두 이름, Sysmon 22, 반복 질의 한계, archives | C06-13~15 | 화면 6-9~6-10 |
| 6.6 | 경보 네 건, 기록 표, GUID 도식 | Q06-04 | 화면 6-11, 도식 6-4 |
| 6.7 | 기준값 확인 | C06-16 | |

## 영상(WL06)

- 강의 6 "자격증명 접근과 외부 통신". 핵심 한 줄: 경보가 없다고 기록이 없는 것은 아니다.
- 화면: Windows PowerShell(C06-08 · C06-11 · C06-14 조회), Discover(Q06-01 · 02 · 03 · 04).
