# REV02 7장 실측 기록

- Core 192.168.0.37, 릴리스 xocrange-core-20261206-31f7b16, Windows 실습 PC OFFICE-WIN01(에이전트 office-win01).
- 실행 위치: Windows 화면의 관리자 PowerShell(OFFICE-WIN01\Docker, PID 8688). 명령은 측정 러너(`\\host.lan\Data\m.ps1`)로 실행했다. 출력은 Core `~/m-out-ch7-run.txt`(본 실습)와 스크래치 m7a~m7e.
- 시각은 KST. Wazuh 시각은 UTC(KST−9). 본 실습은 2026-12-07 03:23:15~03:23:27 KST(2026-12-06 18:23:15~18:23:27 UTC). 1117은 03:23:40.
- 7장을 위해 Core를 바꾸지 않았다. Defender는 켠 채로 진행했다(실시간 보호 · 변조 방지 True).

## 기준값(03:2x, m7a)

| 항목 | 값 |
|---|---|
| Security | Circular, 20971520바이트(20MB), 3776건, 가장 오래된 기록 2026-12-06 06:32:19 |
| System · Application | Circular 20MB, 633건 · 367건 |
| Defender/Operational | Circular, 1052672바이트(1MB), 340건. 가장 오래된 기록 2026-12-06 06:33:14 |
| 서비스 | EventLog · Sysmon64 · WazuhSvc · WinDefend Running, Automatic |
| 1102 · 104 · 1116~1119 | 없음 |
| Defender 최근 400건 | 5007 291 · 1151 27 · 2001 18 · 1000 2 · 1001 1 · 1002 1 |
| 에이전트 수집 채널(ossec.conf) | Application, Security, System, Sysmon/Operational, PowerShell/Operational, Windows Defender/Operational(eventchannel) + active-responses.log |
| Defender | AMServiceEnabled · AntivirusEnabled · RealTimeProtectionEnabled · IsTamperProtected True, 서명 1.437.1.0, 엔진 1.1.25080.5 |
| Wazuh 규칙 | 63103 1102 "The audit log was cleared"(5), 63104 104 "A Windows log file was cleared"(5), 62123 1116(12), 62124 1117(3), 62151 5000(3), 62152 5001(5), 62154 5007(5) |

## 본 실습(m7r)

| 시각(UTC) | 실습 | Windows 기록 | Wazuh |
|---|---|---|---|
| 18:23:15.09 | `$start`, `New-Item C:\Windows\Temp\book2_ch07` | | |
| 18:23:15.25 / .38 | `wevtutil epl` Security · Application → 종료 코드 0, Security.evtx 3215360바이트, Application.evtx 1118208바이트 | Sysmon 1 25133 · 25135(PID 8740 · 1968, 부모 8688) | 없음 |
| | SHA-256 Security D260495440ECC6F6729F08C3C8174CFF1C4573EF1DC6713473ACD228B8D03181, Application B4C98FEACFBDB3900D3ECDDC9A7586605F5F33BE5EA30D15F098E958CE926CE7. 사본의 마지막 RecordId 3776 | | |
| 18:23:15.52 | `wevtutil cl Application` → 0 | Sysmon 1 25137(PID 6328) · System 104 **634** "The Application log file was cleared." | 18:23:17 **63104**(5) |
| 18:23:15.62 | `wevtutil cl Security` → 0 | Sysmon 1 25138(PID **4476**, 부모 8688) · Security 1102 **3777**, SubjectUserName Docker, SubjectLogonId 0x38eb0, **ClientProcessId 4476** | 18:23:17 **63103**(5) |
| 18:23:18.9 | 지운 뒤 Security 1건(3777), Application 0건, 두 파일 크기 69632 | | Sysmon 1(wevtutil) 경보 없음 |
| 18:23:18.95 | EICAR 문자열을 두 변수로 나눠 `Set-Content $dir\eicar-test.txt` → written. 8초 뒤 Test-Path **True** | Defender 1116 **342** 18:23:19, Threat Virus:DOS/EICAR_Test_File, Severe, Process powershell.exe, User OFFICE-WIN01\Docker, Action **Not Applicable** | 18:23:22 **62123**(12) |
| 18:23:40 | (기다림) | Defender 1117 **345**, Action **Quarantine**, Error 0x00000000, remediation User NT AUTHORITY\SYSTEM | 18:23:43 **62124**(3) |
| 18:23:19~18:24:11 | | Defender 5007 343 · 344 · 346 · 347: SpyNet\LastMAPSFailureTimeString 변경(인터넷 없는 실습망에서 MAPS 실패 시각 갱신) | **62154**(5) 다섯 건(341 포함) |
| 이후(m7b) | Test-Path False. Get-MpThreatDetection ActionSuccess True, ThreatStatusID 3, RemediationTime 03:23:40. Get-MpThreat IsActive False, DidThreatExecute True | | |

- 7040 System 635 18:23:35 "Background Intelligent Transfer Service … demand start to auto start" → 61104(3). 실습과 무관한 Windows 동작이다. 책에는 쓰지 않는다.
- 4104 1963 · 1965 → 91837 · 91819는 측정 러너(`iex (gc …m.ps1)`)가 만든 경보. 독자는 러너를 쓰지 않으므로 책에 쓰지 않는다.

## 보존 사본과 Core(m7c, m7d)

- `Get-WinEvent -Path $dir\Security.evtx`: 3776건, RecordId 1~3776. 상위 5379 1762 · 4624 571 · 4672 551 · 4798 419 · 4799 72. 다시 계산한 SHA-256 같음.
- Core archives(전체 회전 파일 포함)에 office-win01 Security 기록 1502건(2144~3776, 빠진 번호 있음). 3776은 4672, systemTime 18:13:09. 3777 1102, 3778 4624(18:23:35).
- 책 명령 `grep -rh '"eventRecordID":"3776"' /var/ossec/logs/archives/ | grep office-win01 | grep '"channel":"Security"' | head -n 1 | python3 -m json.tool | grep -E …` → eventID 4672, systemTime 2026-12-06T18:13:09.2158575Z, eventRecordID 3776. 3.2초.
- 5007의 변경 항목 분류 정규식은 5건만 맞았다(ServiceStartStates). 책에서는 최근 5007 한 건의 Message만 보인다.
- 5000 · 5001 · 5004 · 5010 · 5012 없음. Get-MpPreference DisableRealtimeMonitoring False, ExclusionPath 빈 값.

## 원상복구(m7e)

- `Remove-Item $dir -Recurse` → Test-Path False. WazuhSvc · Sysmon64 · WinDefend Running. RTP · Tamper True. Security 24건, Application 4건(지운 로그는 되돌리지 않는다).

## 화면

- 이벤트 뷰어 사용자 지정 보기: v-sec-1102(Security 1102 3777), v-sys-104(System 104 634), v-def-1116(342), v-def-1117(345). `~/ev7.sh`로 찍고 1280×752로 잘랐다.
- Discover(시간 범위 03:23~03:25 KST): discover-clear 2 hits, discover-defender 2 hits, discover-ch7-alerts 9 hits(63104 · 63103 · 62123 · 62124 · 62154×5). 필드: 63103(3777), 62124(1117).
