# REV02 8장 실측 — 취약점과 보안 설정의 우선순위

- 날짜: 2026-12-07(KST). Core 192.168.0.37, 릴리스 xocrange-core-20261206-b295564. Wazuh v4.14.10. 에이전트 office-win01(002).
- Wazuh 시각은 UTC다. 아래 시각은 KST(UTC+9)로 적는다.

## 기준값(m8a, 04:0x)

| 항목 | 값 |
|---|---|
| OS | Windows 11 Enterprise Evaluation 26H2, 빌드 26300, UBR 9457 |
| 레지스트리 ProductName | Windows 10 Enterprise Evaluation(Windows 11에서 흔한 표기 차이, 책에 쓰지 않음) |
| 설치 · 부팅 | 12/5/2026 10:35:51 PM · 12/6/2026 9:26:58 PM |
| Get-HotFix | KB5129195 · KB5124007(Security Update), KB5126052 · KB5121794(Update), 모두 9/13/2026 |
| Wazuh sys_hotfixes | 11건(Get-HotFix와 수가 다름, 책에 쓰지 않음) |
| Defender | AMProductVersion 4.18.25080.5, 서명 1.437.1.0, 9/17/2025, 445일 |
| auditpol Process Creation | No Auditing |
| Audit 키 | 있음, ProcessCreationIncludeCmdLine_Enabled 없음 |
| ScriptBlockLogging 정책 키 | 있음 |
| EventLog\Security 정책 키 | 없음 |
| RunAsPPL | 2 |
| Security 최대 크기 | 20480KB |
| 4688 | 0건 |
| Manager | vulnerability-detection enabled no(ossec.conf 23행), indexer no |
| 에이전트 SCA | enabled yes, scan_on_start yes, interval 12h, cis_win11_enterprise.yml 1160666바이트 |

## SCA

- 첫 결과: 123 passed, 349 failed, 10 N/A, 26%.
- 04:12:16 재검사에서 26009(Guest 계정)가 N/A → passed(19015). 이후 기준은 124 · 349 · 9 · 26%. 원고 8.2는 이 값(화면 8-1)을 쓴다.
- 관련 항목: 26144 · 26222 failed, 26460 passed, 26270 · 26269 failed, 26177 passed, 26374 · 26376 · 26378 failed, 26375 passed, 26395 · 26403 passed, 26461 failed, 26092 failed, 26426 passed, 26056 failed, 26226~26230 failed.
- 26460은 조건이 any이고 키가 없으면 통과하는 형태가 섞여 있다. 26395 · 26403도 "끄지 않음"이라 키가 없으면 통과.
- 규칙(0570-sca_rules.xml): 19005 점수 30% 미만(9), 19007 failed(7), 19008 passed(3), 19010 failed→passed(3), 19011 passed→failed(9), 19015 N/A→passed(3). 결과가 바뀐 항목만 경보가 난다.

## 고치기(m8b, $t8 = 04:11:42.246 KST)

- auditpol /set Process Creation success enable, New-ItemProperty ProcessCreationIncludeCmdLine_Enabled 1.
- Security 4719 기록 3809 04:11:42(Docker, Process Creation, Success Added, clientProcessId 3260) → 60112(8) 04:11:45.
- whoami /user → 4688 기록 3811 04:11:42, NewProcessId 0x2178, Creator Process ID 0x21f0(8688), 명령줄 "C:\WINDOWS\system32\whoami.exe" /user.
- Restart-Service WazuhSvc 04:11:44.7 → 506 04:11:46, 503 04:11:48, 19015(26009) 04:12:16, 19010(26144) 04:12:19, 19010(26222) 04:12:21, 19005 04:12:31. SCA 126 · 347 · 9 · 26%, 끝난 시각 04:12:08.
- 04:11~04:19 67027(4688) 96건. 04:12 한 분에 79건. 부모 wazuh-agent.exe → auditpol.exe 27건, auditpol → conhost 27건, wazuh-agent → powershell 9건, powershell → SecEdit 8건.
- 04:11:40~04:13 경보 142건(67027 93, 92205 10, 92021 8, 92066 8, 91816 8, 92031 4 등).

## 되돌리기(m8c, 04:17:14)

- auditpol success disable, Remove-ItemProperty(키는 그대로), No Auditing 확인, Restart-Service WazuhSvc.
- 4719 기록 3927 04:17:14 Success removed → 60112 04:17:17.
- 19011(26144) 04:17:45, 19011(26222) 04:17:47, 19005 04:17:58. SCA 124 · 349 · 9 · 26%, 끝난 시각 04:17:35.
- SCA 검사 1분(04:17)의 92205(10, 수준 9) · 92066(8) · 92021(8) · 92031(4) = 30건. 부모 wazuh-agent.exe, SYSTEM, secedit /export · net user. 91816(8)은 4104.
- 되돌린 뒤 4688 97건은 Security 로그에 남아 있다(m8v).

## 확인 실행(m8v)

- C08-04 · C08-05 · C08-06 · C08-07 · C08-09의 원고 형식 명령을 되돌린 뒤 실행해 출력을 확인했다(C08-05 Count는 97, C08-09는 3809 · 3927 두 건 — 원고는 고치기 직후 실행 기준 한 건).

## 화면

- sca-overview · sca-pc-failed · sca-lsass · sca-logsize: 되돌린 뒤(124 · 349) 캡처.
- sca-after-pc: 고친 뒤(126 · 347).
- ev-4719(3809), ev-4688(3811, 이벤트 속성 대화상자를 키보드로 스크롤).
- discover-4688-volume(96), discover-sca-noise(30), discover-sca-change(6).
