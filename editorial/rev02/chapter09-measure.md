# REV02 9장 실측 — 호스트 이상과 파일 판정

- 날짜: 2026-12-07(KST). Core 192.168.0.37, 릴리스 xocrange-core-20261206-d88013b. 에이전트 office-win01(002).
- Wazuh 시각은 UTC다. 아래 시각은 KST(UTC+9)다.

## 기준값(m9a)

- 에이전트 rootcheck: disabled no, windows_apps win_applications_rcl.txt, windows_malware win_malware_rcl.txt. ossec.log에 04:11:46 · 04:17:15 시작, 6초 안에 끝.
- FIM: frequency 43200, 시작 프로그램 폴더 realtime, desktop.ini ignore.
- Manager: rootcheck disabled(Manager 자신), integration 0개, integrations/virustotal.py 있음. ClamAV: Windows Get-Command 없음, office-pc 컨테이너 clamscan 없음. 규칙 0320-clam_av_rules.xml만 있음.
- virustotal.py: syscheck 블록과 md5_after가 있어야 조회, vtapi/v2/file/report, 87105 수준 12.

## 실습(m9b, $t9 = 04:59:35.211)

- New-Item C:\WINDOWS\System32\zsyhide.dll(0바이트).
- book2_ch09.cmd(시작 프로그램, '@echo book2 chapter 9', ASCII, 23바이트) SHA-256 AA5B37ED868405232887EB2E53E498C3B25087F11586635489761D0B10D6D54F.
- 서명: cmd UnknownError(“The form specified for the subject is not one supported…”), 빈 dll UnknownError, whoami.exe Valid.
- Start-MpScan CustomScan → Defender 1000 352 · 1001 353, 04:59:35, Scan Parameters Custom Scan. 1116 없음. Get-MpThreatDetection($t9 뒤) 0. 처음 조회 때는 1000/1001이 아직 없었고(같은 초), 나중 조회(m9c · m9d)에서 확인.
- Restart-Service WazuhSvc 04:59:35.977.
- 554 04:59:37 수준 5, realtime, size 23, sha256 = Get-FileHash, md5 615f28a3a6a165880e24e2ff13f0385f, uname Administrators.
- 513 04:59:38 수준 9, data.title Windows Malware: Ginwui Backdoor, data.file C:\WINDOWS\Sysnative\zsyhide.dll, location rootcheck, groups ossec · rootcheck.
- Sysmon 11: 26437 PID 8688 powershell.exe → book2_ch09.cmd. zsyhide.dll의 Sysmon 11 없음(Sysmon 설정 확인 명령은 출력이 없어 원인을 단정하지 않음).
- 빈 dll SHA-256 E3B0C442…B855.
- 같은 시간대 SCA 검사 잡음(92205 10 등)은 8장과 같아 원고에 다시 쓰지 않음.

## 되돌리기(m9e, 05:07:20)

- Remove-Item 두 파일, Test-Path False 두 개, 세 서비스 Running.
- 553 05:07:22 수준 7. 새 513 없음.
- pm_event: Starting 20:07:23 · Ending 20:07:28(UTC), Ginwui 줄 date_first = date_last = 19:59:38. siem 셸에서 framework python heredoc으로 조회(sqlite3 실행 파일 없음).

## 화면

- discover-513-fields, discover-554-fields(필드 표), ev-sysmon11(26437), ev-1001(353), discover-ch9-alerts(553 · 513 · 554, 04:59~05:09).
