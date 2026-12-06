# REV02 6장 실측 기록

- Core 192.168.0.37, 릴리스 xocrange-core-20261206-983c959, Windows 실습 PC OFFICE-WIN01(에이전트 office-win01).
- 실행 위치: Windows 화면의 관리자 PowerShell(office-win01\docker, PID 8688, ProcessGuid {1b387ab5-5622-6b15-2901-000000000500}). 명령은 측정 러너(`\\host.lan\Data\m.ps1`)로 실행했다. 출력은 Core `~/m-out-ch6-final.txt`.
- 시각은 KST. Wazuh 시각은 UTC(KST−9). 본 실습은 2026-12-07 01:08:25~01:08:41 KST(2026-12-06 16:08:25~16:08:41 UTC).
- 6장을 위해 Core를 바꾸지 않았다.

## 기준값(01:00~01:02)

| 항목 | 값 |
|---|---|
| LSA 보호 | `HKLM:\SYSTEM\CurrentControlSet\Control\Lsa` RunAsPPL 2, RunAsPPLBoot 2 |
| 시작 기록 | System · Wininit 12, 2026-12-06 21:27:05 "LSASS.exe was started as a protected process with level: 4." (부팅 21:26:58) |
| VBS · Credential Guard | VirtualizationBasedSecurityStatus 0, SecurityServicesConfigured {0}, Running {0}(꺼짐) |
| lsass | PID 868, StartTime 21:27:05 |
| Sysmon ProcessAccess | include: TargetImage end with `\lsass.exe` 하나 |
| Sysmon NetworkConnect | include 14개: powershell, pwsh, cmd, rundll32, regsvr32, mshta, certutil, bitsadmin, wscript, cscript, curl(Image end with), C:\Users\, C:\ProgramData\, C:\Windows\Temp\(begin with) |
| Sysmon DnsQuery | exclude 6개: .microsoft.com, .windowsupdate.com, .msftncsi.com, .windows.com, .bing.com(end with), wpad(is) |
| 기존 Sysmon 10(최근 200건, 01:01) | svchost→lsass 0x1000 167, 0x2000 17 · MsMpEng 0x1000 8, 0x101000 2 · MicrosoftEdgeUpdate 0x1000 6 |
| DNS | 서버 172.30.70.1. host.lan → 172.30.70.1, office-pc → 10.20.70.21. 그 밖의 이름(web, web.lan, siem, core, example.com …)은 9002(DNS server failure). 인터넷 없음 |
| 기존 Sysmon 22 | OneDrive · Edge · Widgets · svchost가 g.live.com, ecs.office.com 등을 물어 9002 반복 |
| web 서버 | `GET http://10.20.32.80:8080/` 200, 331바이트 |

## 본 실습(01:08:25~01:08:41)

| 시각(UTC) | 실습 | Windows 기록 | Wazuh |
|---|---|---|---|
| 16:08:25.08 | `$start`, RunAsPPL 2/2, Wininit 12 | 4104 1838 | 없음 |
| 16:08:25.25 | `$l = Get-Process lsass` · Id 868 · StartTime 12/6/2026 9:27:05 PM · `Path=[] Handle=[]` | Sysmon 10 **24189** powershell(8688) → lsass, GrantedAccess **0x1000**, CallTrace ntdll+161284 · KERNELBASE+23b56 · …assembly\Na…(.NET) · 4104 1839 | 4104 1839 → **91815**(4) Powershell executing process discovery. Sysmon 10 경보 없음 |
| 16:08:28.47 / 30.53 / 32.53 | `Invoke-WebRequest http://10.20.32.80:8080/?book=book2-ch06` 2초 간격 3회 · 200 · 331바이트 | Sysmon 3 **24190 · 24191 · 24192** 172.30.70.2:**50650 · 50651 · 50652** → 10.20.32.80:8080, ProcessGuid …-2901-… | Sysmon 3 경보 없음. web: ModSecurity 920350 → **119671**(5) 세 건, data.transaction.remote_address 10.20.70.10, remote_port **50650 · 50651 · 50652** |
| (web) | Apache 접근 로그 `10.20.70.10 - - [06/Dec/2026:16:08:30 +0000] "GET /?book=book2-ch06 HTTP/1.1" 200 331 "-" "Mozilla/5.0 (Windows NT; Windows NT 10.0; en-US) WindowsPowerShell/5.1.26100.9444"` · 16:08:32 · 16:08:34 | — | 31xxx 경보 없음(200). archives에만 있음. xOC 자체 규칙 110003 · 110007 · 110008(3)은 있다 |
| 16:08:38 | `Clear-DnsClientCache` 후 `Resolve-DnsName office-pc` → 10.20.70.21, `book2-ch06.invalid` → DNS server failure | **Sysmon 22 없음**(같은 창이 앞서 물은 이름) · Clear-DnsClientCache가 WmiPrvSE 시작(Sysmon 1 24195)과 Sysmon 12 두 건 | 없음 |
| 16:08:41 | `$end` · Defender 이벤트 없음 · RealTimeProtectionEnabled True | | |

- Path와 Handle이 빈 것: Path는 모듈 목록(VM_READ)이, Handle은 PROCESS_ALL_ACCESS가 필요하다. 보호된 lsass가 거부했고 PowerShell 속성은 오류를 숨기고 빈 값을 돌려준다. StartTime은 PROCESS_QUERY_LIMITED_INFORMATION(0x1000)으로 열려 성공했고 그 열기만 Sysmon 10으로 남았다.
- 웹 서버 시각(16:08:30)이 Sysmon 3(16:08:28.478)보다 2초 늦다. 두 PC 시계 차이. 연결은 시각보다 출발 포트로 잇는다(실습망 주소 변환 후에도 포트가 유지됨).
- 앞선 측정에서도 같은 요청 세 번(16:03:40~44 UTC, Sysmon 3 24004~24006, 포트 50644~50646, Apache 16:03:42~46)이 있었다. 책에는 16:08만 쓴다.

## LSASS 열기 시험(보조 측정, 01:04:32)

- Add-Type으로 kernel32 OpenProcess를 불러 lsass(868)를 세 가지 권한으로 열었다.

| 요청 권한 | 결과 | Sysmon 10 |
|---|---|---|
| 0x1000(PROCESS_QUERY_LIMITED_INFORMATION) | 핸들 3360 | 24032 access 0x1000 |
| 0x1410(QUERY_INFORMATION · VM_READ · QUERY_LIMITED) | 핸들 0, 오류 5(액세스 거부) | 없음 |
| 0x1fffff(PROCESS_ALL_ACCESS) | 핸들 0, 오류 5 | 없음 |

- 거부된 열기는 Sysmon 10을 남기지 않았다. 덤프 도구가 쓰는 VM_READ 권한은 이 PC에서 막힌다.
- Add-Type은 csc.exe로 임시 DLL을 컴파일해 Sysmon 11 세 건 → 92213(15) 세 건을 냈다(C:\Users\Docker\AppData\Local\Temp\pudnndbw\…). 책의 실습 명령에서는 Add-Type을 빼고 Get-Process의 속성(StartTime · Path · Handle)으로 같은 결과를 보였다.
- Wazuh 규칙 92900(수준 12)은 sysmon_event_10에서 TargetImage lsass.exe, GrantedAccess 0x1010 또는 0x40, SourceImage가 Program Files · wmiprvse가 아닐 때 난다(0945-sysmon_id_10.xml). 이번 0x1000은 해당하지 않는다. office-win01의 Sysmon 3 · 10 · 22에서 경보가 난 기록은 alerts.json 전체에 없다.

## DNS와 Sysmon 22(보조 측정)

| 시각(UTC) | 프로세스 | 질의 | Sysmon 22 |
|---|---|---|---|
| 16:03:54(UtcTime, archives 16:03:59) | powershell 8688 | book2-ch06.invalid | 24011 QueryStatus 9002 |
| 16:04:36(UtcTime, archives 16:04:41) | powershell 8688 | web · office-pc · ch06-test.invalid · www.example.org | 24037 9002 · **24038 0, 10.20.70.21;** · 24039 9002 · 24040 9002 |
| 16:08:38 | powershell 8688 | office-pc · book2-ch06.invalid(캐시 비움 후) | 없음 |
| 16:09:19 | powershell 8688 | ch06-n1.invalid · ch06-n2.invalid · (캐시 비움) ch06-n2.invalid · office-pc | 24217 · 24218만(두 번째 ch06-n2와 office-pc 없음) |
| 16:10 | 새 powershell 3256 | office-pc 등 9개 | 24243 office-pc 0 · 24244~24251 9002, 모두 남음 |

- Get-DnsClientCache(01:04:39, 01:08:57)는 WmiPrvSE.exe가 캐시의 이름마다 Sysmon 22를 남겼다(24108~24137, 24207 · 24208, QueryStatus 9701 또는 0). 9701은 캐시에 기록 없음.
- 같은 프로세스가 같은 이름을 다시 물으면 DNS 캐시를 비워도 Sysmon 22가 다시 남지 않았다. 다른 프로세스는 다시 남는다. Sysmon 22는 질의를 모두 세는 로그가 아니다.
- 질의 결과 기록: 성공은 QueryStatus 0과 QueryResults 주소, 실패는 9002(DNS 서버 실패)와 QueryResults "-".
- 책에는 독자가 처음 묻는다고 보고 24038 · 24011을 기록 예로 쓴다.

## Wazuh 확인 방법

- alerts: siem 컨테이너 `/var/ossec/logs/alerts/alerts.json`(회전 후 `alerts/2026/Dec/ossec-alerts-06-092.json`).
- archives: `grep -rh '"eventRecordID":"24189"' /var/ossec/logs/archives/` → eventID 10, rule 항목 없음. Apache 줄은 `grep -rh 'book2-ch06 HTTP' /var/ossec/logs/archives/`.
- Discover: Q06-01 `agent.name:"office-win01" and rule.id:"91815"`, Q06-02 `agent.name:"office-win01" and data.win.system.eventID:("3" or "10" or "22")` → No results, Q06-03 `rule.id:"119671" and data.transaction.remote_address:"10.20.70.10"` → 16:08에 세 건.

## 원상복구

- 파일 · 서비스 · 설정을 만들거나 바꾸지 않았다. DNS 캐시만 비웠다(Clear-DnsClientCache, 책에서는 쓰지 않음).
- 16:08:41 RunAsPPL 2/2 그대로, Defender RealTimeProtectionEnabled True, Defender 이벤트 없음.

## 원고 명령 검증(03:05)

- C06-02 → NetworkConnect include 14 · ProcessAccess include 1 · DnsQuery exclude 6. C06-08($start 01:08:00) → 24189. C06-11 → 24190~24192 세 줄. C06-14($start 01:03:50) → 24011 · 24038 포함(다른 질의 섞임). C06-06 → svchost 0x1000 168 · 0x2000 17 · MicrosoftEdgeUpdate 8 · MsMpEng 0x1000 3 · powershell 0x1000 3 · MsMpEng 0x101000 1(측정 뒤라 01:01 값과 다름).
