# REV02 3장 실측 기록

- Core 192.168.0.37, 릴리스 xocrange-core-20261206-3f0692a, Windows 실습 PC OFFICE-WIN01(에이전트 office-win01).
- 실행 위치: Windows 화면의 관리자 PowerShell(office-win01\docker). 명령은 측정 러너(`\\host.lan\Data\m.ps1`)로 한 세션에서 실행하고 출력은 `m-out-ch3-*.txt`로 남겼다.
- 시각은 KST. Wazuh 시각은 UTC(KST−9).

## 기준값(20:27)

| 항목 | 값 |
|---|---|
| 서비스 | WazuhSvc · Sysmon64 · LanmanServer · LanmanWorkstation Running, Seclogon Stopped(Manual) |
| Administrators | Administrator(사용 안 함), Docker |
| Remote Desktop Users | victim(…-1001) |
| 감사 정책 | Logon 성공·실패, Logoff 성공, Special Logon 성공, User Account Management 성공, Security Group Management 성공, Audit Policy Change 성공, Sensitive Privilege Use 감사 안 함 |
| 공유 | ADMIN$ · C$ · IPC$ |
| UAC | EnableLUA 0 |
| Defender | 실시간 보호 · 변조 방지 켜짐 |

## 현재 계정으로 연 IPC$ (20:29:02)

- `net.exe use \\127.0.0.1\IPC$` 성공. Security에 4624 · 4648 · 4672 없음. 현재 로그온 세션의 자격 증명을 재사용했다.
- 그래서 REV01 실습 35(IPC$)는 본문에서 뺐다.

## 명시적 자격 증명으로 C$ 접속 (21:05:34)

- `$cred = Get-Credential -UserName victim` (암호는 소유자가 대화 상자에 입력).
- `New-PSDrive -Name B3 -PSProvider FileSystem -Root \\127.0.0.1\C$ -Credential $cred` → `Access is denied`. 드라이브는 만들어지지 않았다. `net.exe use` 목록에도 없음.

| RecordId | 이벤트 | 내용 |
|---|---|---|
| 2529 | 4648 | Subject Docker(…-1000) LogonId 0x3A5CF, Account Whose Credentials Were Used victim(도메인 빈칸), Target Server OFFICE-WIN01, Process ID 0x4 · Process Name -, Network Address 127.0.0.1 · Port 445 |
| 2530 | 4624 | Logon Type 3, Subject S-1-0-0, New Logon victim(…-1001) LogonId 0x142129C, Elevated Token No, Workstation OFFICE-WIN01, Source 127.0.0.1:63680, NtLmSsp · NTLM · NTLM V2 · Key Length 128 |
| 2531 | 4634 | victim LogonId 0x142129C, Logon Type 3 |

- 인증은 성공(4624)했고 거부는 공유 권한 단계에서 났다. victim은 Administrators가 아니어서 관리 공유 C$에 접근할 수 없다. 4625는 없다.
- 4648의 Process ID 0x4는 System 프로세스이다. SMB 클라이언트(커널)가 대신 로그온을 시도했다.

### Wazuh(12:05:36 UTC)

| 이벤트 | alerts.json | archives.json |
|---|---|---|
| 4648 2529 | 없음 | 있음(규칙 일치 없음) |
| 4624 2530 | 60106(3) Windows Logon Success | 있음 |
| 4634 2531 | 60137(3) Windows User Logoff | 있음 |

- 2장 4624 유형 3(attacker → 10.20.70.21)은 92657(6)이었다. 이번 4624는 출발지가 127.0.0.1이라 92657이 아니라 60106이다.
- archives는 Indexer에 색인하지 않는다(ossec.conf logall no · logall_json yes, filebeat archives 모듈 꺼짐). Discover에서 4648을 찾을 수 없고 Manager의 archives.json에서 찾는다.

## 다른 이름으로 나가는 로그온, 유형 9 (20:28:28)

- `Add-Type`으로 advapi32 LogonUserW를 불러 `LogonUserW('fakeadmin','CORP','',9,3,...)` → True. 암호 인자는 빈 문자열.
- 4624 2481: Logon Type 9, Subject · New Logon 모두 Docker, 새 LogonId 0x13A4218, Network Account Name fakeadmin, Network Account Domain CORP, Logon Process Advapi, Authentication Package Negotiate, Process powershell.exe.
- 4672 2482: 같은 LogonId에 특권(SeSecurityPrivilege, SeDebugPrivilege 등).
- 경보: 4624 → 67022(3) Non network or service local logon, 4672 → 67028(3), 4634 2483 → 67023(3).

## Add-Type 부작용

- C# 컴파일이 임시 폴더에 DLL을 만들었다. Sysmon 11 17785 · 17786 · 17794 → 92213(15) Executable file dropped in folder commonly used by malware.
- 수준 15지만 공격이 아니다. 3.5의 사례로 쓴다.

## 계정 생성과 관리자 그룹 (20:28:31)

- `New-LocalUser -Name book2_ch03 -NoPassword -Disabled` → SID …-1002. Administrators 추가 → 제거 → 계정 삭제.

| RecordId | 이벤트 | 규칙(수준) |
|---|---|---|
| 2484 | 4728 | 60160(5) |
| 2485 | 4720 | 60109(8) |
| 2486 | 4738 | 60110(8) |
| 2487 | 4732 | 60154(12) |
| 2489 | 4733 | 60154(12) |
| 2491 | 4729 | 60160(5) |
| 2492 | 4726 | 60111(8) |

- 4724(암호 재설정)는 없다. -NoPassword로 만들었기 때문이다.
- net.exe 실행(Sysmon 1)은 92037(3) · 92033(3).

## 감사 정책 변경 (20:28:35)

- Logon(GUID {0CCE9215-69AE-11D9-BED3-505054503030}) 성공 감사를 끄고 바로 켰다. 출력 Failure → Success and Failure.
- 4719 2493 Success removed, 2494 Success added. 둘 다 60112(8).

## 92213 전체(2026-12-06, office-win01)

| UTC | RecordId | Image | TargetFilename |
|---|---|---|---|
| 06:57:24 | 16273 | powershell.exe | __PSScriptPolicyTest_….ps1 |
| 10:39:22 | 17543 | powershell.exe | __PSScriptPolicyTest_….ps1 |
| 11:28:28 | 17785 | powershell.exe | 4repuolm.dll |
| 11:28:28 | 17786 | powershell.exe | 4repuolm.cmdline |
| 11:28:29 | 17794 | csc.exe | 4repuolm.dll |
| 11:58:55 | 18147 | msedge.exe | cookies.json |
| 12:33:46 | 20971 | powershell.exe | __PSScriptPolicyTest_….ps1 |

- PowerShell을 새로 열 때 실행 정책 확인용 임시 스크립트(__PSScriptPolicyTest_*.ps1)를 만들어 92213이 난다. Edge가 처음 실행될 때도 났다(11:58, 실수로 열린 창).
- Discover 24시간 범위로 16건(전날 것 포함).

## 원상복구 (22:04:34)

- `Remove-LocalUser -Name victim` → 4729 2793(None 그룹에서 제거), 4733 2794(Remote Desktop Users에서 제거), 4726 2795.
- Remote Desktop Users 비어 있음. Administrators: Administrator, Docker.
- 감사 정책 3.1 값과 같음. Defender RealTimeProtectionEnabled True, IsTamperProtected True.
- 저자 정리(본문 밖): 촬영용 이벤트 뷰어 사용자 지정 보기 View_0~6.xml 삭제.

## 화면 촬영

- 이벤트 뷰어: 기록 한 건만 고르는 보기 파일(`v-<id>-<record>.xml`)을 공유 폴더에 두고 `eventvwr.exe /v:`로 열었다. 처음 열 때 "snap-in is not responding" 대화 상자가 한 번 나와 Cancel로 닫았다.
- 이번 촬영에서는 noVNC 마우스가 듣지 않아 설명 칸을 스크롤하지 못했다. 화면은 설명의 위쪽만 쓰고 나머지 필드는 본문 표로 보인다.
- Discover: Playwright. data.win.* 필드는 펼친 문서를 잘라 썼다.

## 촬영·측정 중 사고

- 촬영 스크립트의 Alt+F4가 이벤트 뷰어 대신 PowerShell 창과 데스크톱에 들어가 Docker 세션이 로그아웃되었다. 이어 입력한 글자가 로그인 암호 칸에 들어가 Docker 로그온 실패가 몇 건 남았다(Security 2532~2792 구간). 21:26 KST에 Windows 컨테이너를 재시작해 자동 로그온으로 되돌렸다. 이후 스크립트는 화면 크기로 이벤트 뷰어가 떠 있는지 확인한 뒤 닫는다.
- 이벤트 뷰어 창이 위쪽 절반으로 붙은 상태로 저장되어 열렸다. Win+↑ 대신 Alt+Space → X로 최대화했다.

- 측정 러너를 입력하는 동안 PowerShell 창이 포커스를 잃어 명령이 Edge 검색창으로 들어갔다(인터넷이 없어 검색은 실패). Edge를 닫고 다시 실행.
- QEMU 키 입력에서 글자 하나가 빠져(`Get-Cotent`) 러너 줄을 `iex (gc //host.lan/Data/m.ps1 -Raw)`로 줄였다.
