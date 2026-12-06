# REV02 4장 구성안 — 서비스와 작업을 이용한 지속화

작성 2026-12-06. REV01 4장(kt66, 서비스 · 예약 작업 · Run 키 · osquery)을 xOC Range Core 기준으로 다시 짠다. 문체 · 명령 번호는 1~3장과 같다(C04-nn, Q04-nn).

## Core에서 확인한 기준값 (2026-12-06 22:52 KST, 릴리스 core-20261206-36d6347)

| 항목 | 값 |
|---|---|
| 서비스 | WazuhSvc · Sysmon64 · Schedule Running. osqueryd 없음 |
| 감사 정책 | Security System Extension · Other Object Access Events 감사 안 함 → 4697 · 4698이 기본으로 남지 않음 |
| osquery | 설치 안 됨, 에이전트 wodle disabled |
| Sysmon | ProcessCreate 전부, RegistryEvent는 `\CurrentVersion\Run` 등 |

## REV01에서 바꾸는 것

- kt66 이름 → Core 이름. Wazuh 검색은 wazuh-alerts-*만 쓴다(archives는 색인하지 않음, 3장). 경보 없는 4697 · 4699는 Manager archives.json에서 찾는다.
- **감사 정책 두 하위 범주를 켜고 4.6에서 끈다.** Core의 Windows는 기본값에서 4697 · 4698이 남지 않는다.
- **4.5 osquery → PowerShell 현재 상태 조회.** Core의 Windows에 osquery가 없다. 설치하지 않는다(교육 범위 밖, Core 변경 없음). osquery가 없다는 것 자체를 C04-16으로 확인한다.
- 예약 작업은 REV01처럼 ONLOGON + /run. 실행 근거는 Sysmon 1(부모 Schedule 서비스).
- 실측에서 나온 사례 두 개를 쓴다: 92205(수준 9, SYSTEM PowerShell의 __PSScriptPolicyTest, 3.5와 연결), 92041(수준 10, reg.exe 명령 줄을 Base64로 오탐).
- 4697의 clientProcessId로 sc.exe의 Sysmon 1을 잇는다.

## 절 구성

| 절 | 내용 | 명령 · 검색 |
|---|---|---|
| 4.1 | 기준값, 감사 정책, 이름 사전 확인, $start · 감사 켜기 | C04-01~04 |
| 4.2 | 서비스 등록, 7045 · 4697, 61138, archives | C04-05~08, Q04-01~02 |
| 4.3 | 예약 작업, 작업 XML, /run, 4698 · Sysmon 1, 60228 · 92205 | C04-09~12, Q04-03~04 |
| 4.4 | Run 값, Sysmon 13, 92302 · 92041 | C04-13~15, Q04-05 |
| 4.5 | osquery 없음, PowerShell 현재 상태, 경보 한눈에 | C04-16~19, Q04-06 |
| 4.6 | 원상복구, 4699 · Sysmon 12, 감사 정책 되돌림 | C04-20~25 |
