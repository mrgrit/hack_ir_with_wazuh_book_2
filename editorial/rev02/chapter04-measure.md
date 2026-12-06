# REV02 4장 실측 기록

- Core 192.168.0.37, 릴리스 xocrange-core-20261206-36d6347, Windows 실습 PC OFFICE-WIN01(에이전트 office-win01).
- 실행 위치: Windows 화면의 관리자 PowerShell(office-win01\docker). 명령은 측정 러너(`\\host.lan\Data\m.ps1`)로 한 세션에서 실행하고 출력은 `m-out-ch4-run.txt` · `m-out-ch4-restore.txt`로 남겼다.
- 시각은 KST. Wazuh 시각은 UTC(KST−9).

## 기준값(22:52)

| 항목 | 값 |
|---|---|
| 서비스 | WazuhSvc · Sysmon64 · Schedule Running(Automatic). osqueryd 없음 |
| osquery | `C:\Program Files\osquery` 없음. 에이전트 ossec.conf의 osquery wodle은 `<disabled>yes</disabled>`, ossec.log "Module disabled. Exiting..." |
| 감사 정책 | Security System Extension(0CCE9211) 감사 안 함, Other Object Access Events(0CCE9227) 감사 안 함, System Integrity 성공·실패 |
| Sysmon | v15.22, 설정 `C:\OEM\sysmon.xml`(4145바이트). ProcessCreate 모두 기록(exclude 빈 목록). RegistryEvent include: TargetObject contains `\CurrentVersion\Run`, `\CurrentVersion\Winlogon\` 등(서비스·TaskCache 키도 기록됨) |
| 이름 사전 확인 | `sc.exe query book2_ch04_svc` → 1060, `C:\Windows\Temp\book2_ch04_missing.exe` 없음, HKCU Run에는 OneDrive · MicrosoftEdgeAutoLaunch_… 두 값 |
| 루트 예약 작업 | MicrosoftEdgeUpdateTaskMachineCore/UA, OneDrive Reporting/Standalone Update/Startup Task |
| 에이전트 수집 채널 | Application · Security · System · Sysmon/Operational · PowerShell/Operational · Windows Defender/Operational |

## 감사 정책 켜기 (22:53:51)

- `auditpol /set /subcategory:{0CCE9211…} /success:enable`, `{0CCE9227…}` 같은 방식 → 둘 다 Success.
- 4719 2865 · 2866 → 60112(8) 두 건.

## 서비스 등록 (22:53:51)

- `sc.exe create book2_ch04_svc binPath= C:\Windows\Temp\book2_ch04_missing.exe start= demand` → `[SC] CreateService SUCCESS`.
- qc: TYPE 10 WIN32_OWN_PROCESS, START_TYPE 3 DEMAND_START, BINARY_PATH_NAME 지정 경로, SERVICE_START_NAME LocalSystem. query: STATE 1 STOPPED, WIN32_EXIT_CODE 1077(0x435, 시작한 적 없음).

| 채널 · RecordId | 이벤트 | 내용 | Wazuh |
|---|---|---|---|
| System 630 | 7045 | Service Name book2_ch04_svc, File Name 경로, user mode service, demand start, LocalSystem | 61138(5) New Windows Service Created |
| Security 2867 | 4697 | Subject Docker(…-1000) Logon ID 0x38EB0, Service Type 0x10, Start Type 3, Service Account LocalSystem | 경보 없음, archives에만 있음(규칙 없음) |
| Sysmon 22464 | 1 | sc.exe create 명령 줄, User OFFICE-WIN01\Docker, Parent powershell.exe | 경보 없음 |
| Sysmon 22465 | 12 | services.exe CreateKey HKLM\System\CurrentControlSet\Services\book2_ch04_svc | 경보 없음 |
| Sysmon 22469 | 13 | services.exe SetValue …\book2_ch04_svc\ImagePath = 경로 | 92307(3) Evidence of new service creation found in registry |

- 7045 설명에는 등록 수행자가 없다. 이벤트 머리글의 User 칸(System의 Security UserID)에 OFFICE-WIN01\Docker가 있다. 4697은 설명의 Subject에 계정과 Logon ID를 적는다. 같은 Logon ID 0x38EB0이 4698 · 4699에도 나온다.

## 예약 작업 (22:53:55)

- `schtasks.exe /create /tn book2_ch04_task /tr "powershell.exe -NoProfile -Command Write-Output book2-ch04-task" /sc ONLOGON /ru SYSTEM` → SUCCESS.
- `/query /xml`: Author OFFICE-WIN01\Docker, UserId S-1-5-18, LogonTrigger(StartBoundary 2026-12-06T22:53:00), Exec powershell.exe + Arguments.
- `/run` → SUCCESS. Get-ScheduledTaskInfo 바로: LastTaskResult 267009(0x41301 실행 중), 10초 뒤 0.

| 채널 · RecordId | 이벤트 | 내용 | Wazuh |
|---|---|---|---|
| Security 2868 | 4698 | Subject Docker 0x38EB0, Task Name \book2_ch04_task, Task Content(XML 전체, RunLevel LeastPrivilege) | 60228(4) A scheduled task was created |
| Sysmon 22486 | 1 | schtasks.exe /create … | 경보 없음 |
| Sysmon 22494 | 1 | powershell.exe -NoProfile -Command Write-Output book2-ch04-task, User NT AUTHORITY\SYSTEM, Parent svchost.exe -k netsvcs -p -s Schedule | 경보 없음 |
| Sysmon 22498 | 11 | SYSTEM powershell.exe → C:\Windows\SystemTemp\__PSScriptPolicyTest_….ps1 | 92205(9) Powershell process created an executable file in Windows root folder |
| Sysmon 22487~22490 | 12 · 13 | svchost(Schedule) TaskCache\Tree\book2_ch04_task 키 생성 · Id · Index | 경보 없음 |

- 작업 실행 결과(문구)는 콘솔에 보이지 않는다. SYSTEM 세션 0에서 실행되었다. 실행 근거는 Sysmon 1(부모 Schedule 서비스)과 LastTaskResult 0.
- 92205는 3장 92213과 같은 원인(PowerShell 시작 때 실행 정책 확인용 임시 스크립트). SYSTEM은 임시 폴더가 C:\Windows\SystemTemp라 "Windows 루트 폴더" 규칙에 걸렸다.

## Run 값 (22:54:06)

- `reg.exe add HKCU\Software\Microsoft\Windows\CurrentVersion\Run /v book2_ch04_run /t REG_SZ /d C:\Windows\Temp\book2_ch04_missing.exe` → The operation completed successfully. 재조회 REG_SZ 경로.

| 채널 · RecordId | 이벤트 | 내용 | Wazuh |
|---|---|---|---|
| Sysmon 22500 | 1 | reg.exe add … 명령 줄, Parent powershell.exe, User Docker | 92041(10) Value added to registry key has Base64-like pattern |
| Sysmon 22501 | 12 | reg.exe CreateKey HKU\S-1-5-21-…-1000\…\Run | 경보 없음 |
| Sysmon 22502 | 13 | reg.exe SetValue HKU\S-1-5-21-…-1000\…\Run\book2_ch04_run, Details 경로 | 92302(6) Registry entry to be executed on next logon was modified using command line application reg.exe |

- HKCU로 입력했지만 이벤트는 HKU\<사용자 SID>로 남는다.
- 92041(수준 10)은 92302(수준 6)보다 높다. 명령 줄의 `/d C:\Windows\Temp\book2_ch04_missing.exe`를 Base64 비슷한 문자열로 본 규칙이다. 실제 Base64 값은 없다.

## 현재 상태(PowerShell, 22:54)

- `Get-CimInstance Win32_Service`: PathName 경로, StartMode Manual, StartName LocalSystem, State Stopped.
- `Get-ScheduledTask`: State Ready, Execute powershell.exe, Arguments, UserId SYSTEM, Trigger MSFT_TaskLogonTrigger.
- `Get-ItemProperty HKCU:\…\Run`: book2_ch04_run 경로.

## 같은 시각의 다른 경보

- 4104 1237 · 1275 → 91837(4): 측정 러너의 `iex (gc …)` 스크립트 블록. 실습 명령이 아니다.
- Defender 5007 328 → 62154(5): SpyNet\LastMAPSFailureTimeString 갱신(클라우드 조회 실패 시각). 인터넷 없는 실습망에서 주기적으로 나온다. 실습과 관계없다.

## 원상복구 (22:55:33)

- 삭제 전 확인: qc · query STOPPED, 작업 Ready(Logon Mode Interactive/Background), Run 값 그대로.
- `sc.exe delete` → DeleteService SUCCESS, `schtasks.exe /delete … /f` → SUCCESS, `reg.exe delete … /v book2_ch04_run /f` → The operation completed successfully.
- 재조회: 서비스 1060, 작업 "ERROR: The system cannot find the file specified.", 값 "ERROR: The system was unable to find the specified registry key or value."

| 채널 · RecordId | 이벤트 | 내용 | Wazuh |
|---|---|---|---|
| Security 2869 | 4699 | Subject Docker 0x38EB0, Task Name \book2_ch04_task | 경보 없음, archives에만 있음 |
| Sysmon 22553 · 22554 | 13 | services.exe …\book2_ch04_svc\DeleteFlag 1, Start 4 | 경보 없음 |
| Sysmon 22555 | 12 | services.exe DeleteKey …\Services\book2_ch04_svc | 경보 없음 |
| Sysmon 22557 | 12 | svchost DeleteKey TaskCache\Tree\book2_ch04_task | 경보 없음 |
| Sysmon 22559 | 12 | reg.exe DeleteValue …\Run\book2_ch04_run | 경보 없음 |

- 서비스 삭제는 System · Security 이벤트를 남기지 않았다. Sysmon 12 DeleteKey가 근거다.
- 감사 정책 되돌림: 두 하위 범주 No Auditing, 4719 2870 · 2871 → 60112(8).
- WazuhSvc · Sysmon64 Running, Defender RealTimeProtectionEnabled True, IsTamperProtected True.

## 측정 중 사고

- WL03 녹화 직후 첫 러너 입력이 `iex (gc1;0;1_host…`로 깨졌다(noVNC 녹화가 끝난 뒤 키 상태가 남음). Shift · Ctrl · Alt 키를 한 번씩 보내고 다시 입력해 정상.

## 92205 빈도

- 2026-12-05 23:00~12-06 23:00 KST에 office-win01 92205가 30건. 모두 Image powershell.exe, User NT AUTHORITY\SYSTEM, TargetFilename C:\Windows\SystemTemp\__PSScriptPolicyTest_*.ps1. SYSTEM으로 PowerShell이 시작될 때마다 난다.
- Discover 화면 `discover-ch4-alerts`는 시간 범위를 22:50~23:00 KST로 고정해 이번 실습의 6건만 보였다. 24시간 범위로는 61건이다.

## 화면 촬영

- 이벤트 뷰어: 기록 한 건만 고르는 보기 파일(`v-7045-630.xml` 등 5개)을 공유 폴더에 두고 `eventvwr.exe /v:`로 열었다. 닫기 전에 화면 크기로 이벤트 뷰어가 떠 있는지 확인했다(3장 사고 대책). 촬영 전 PowerShell 창을 `cls`로 비워 크기 기준을 맞췄다.
- 촬영 뒤 사용자 지정 보기 View_0~4.xml 삭제(본문 밖).
- Discover: Playwright 1280×800 · 배율 1.5. data.win.* 필드는 펼친 문서에서 고른 행만 이어 붙였다.
