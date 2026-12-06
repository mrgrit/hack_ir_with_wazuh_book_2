# REV02 3장 구성안 — 자격 증명과 계정 권한의 변화

작성 2026-12-06. REV01 3장(kt66, 실습 35~37·50)을 xOC Range Core 기준으로 다시 짠다. 문체·명령 번호는 1·2장과 같다(C03-nn, Q03-nn).

## Core에서 확인한 기준값 (2026-12-06 20:27 KST, 릴리스 core-20261206-3f0692a)

| 항목 | 값 |
|---|---|
| 컴퓨터 · 계정 | OFFICE-WIN01, office-win01\docker |
| 서비스 | WazuhSvc · Sysmon64 · LanmanServer · LanmanWorkstation Running, Seclogon Stopped(Manual) |
| 로컬 계정 | Administrator(사용 안 함), Docker(…-1000), victim(…-1001, 2장에서 만듦), Guest · DefaultAccount · WDAGUtilityAccount(사용 안 함) |
| Administrators(S-1-5-32-544) | Administrator, Docker |
| Remote Desktop Users(S-1-5-32-555) | victim |
| 감사 정책 | Logon 성공·실패, Logoff 성공, Special Logon 성공, User Account Management 성공, Security Group Management 성공, Audit Policy Change 성공, Sensitive Privilege Use 감사 안 함 |
| 공유 | ADMIN$ · C$ · IPC$, Z: = \\host.lan\Data |
| UAC | EnableLUA 0 |
| Defender | 실시간 보호 · 변조 방지 켜짐 |

## REV01에서 바꾸는 것

- kt66 이름 → Core 이름. 저자 SSH 수집 대신 Windows 화면의 관리자 PowerShell.
- **암호를 명령 줄에 쓰지 않는다.** REV01 `net.exe use … /user:victim 'Victim!2026'`는 Sysmon 1 CommandLine과 경보 92037 full_log에 암호가 남는다. REV02는 `Get-Credential`로 받고 `New-PSDrive -Credential`로 접속한다.
- **실습 35와 36을 한 절로 합친다.** 현재 계정으로 연 `\\127.0.0.1\IPC$`는 Security에 4624를 남기지 않았다(2026-12-06 20:29 실측). 명시적 자격 증명으로 C$에 접속하면 4648 · 4624 유형 3 · 접근 거부가 한 번에 생긴다.
- **유형 9 로그온은 암호 인자를 빈 문자열로 둔다.** NewCredentials는 암호를 확인하지 않는다(20:28 실측 True). 가짜 값도 쓰지 않는다.
- **실습 37 계정은 `-NoPassword -Disabled`로 만든다.** 로그인하지 않는 계정이라 암호가 필요 없다. 4724(암호 재설정)가 생기지 않는다.
- **Add-Type 부작용을 다룬다.** C# 컴파일이 임시 폴더에 DLL을 만들어 92213(수준 15) "Executable file dropped in folder commonly used by malware"가 3건 났다. 수준이 높아도 공격이 아닌 사례로 쓴다.
- victim 계정은 3장 끝 원상복구에서 지운다(2장 결정).

## 절 구성(가안)

| 절 | 제목 | 독자가 하는 일 | 완료 기준 |
|---|---|---|---|
| 도입 | 학습 목표 · 준비와 완료 기준 | — | — |
| 3.1 | 실습 전 기준값 | 계정 · 그룹 · 감사 정책 · 서비스 기록 | 기준값 표 |
| 3.2 | 명시적 자격 증명과 네트워크 로그온 | `Get-Credential` → `New-PSDrive \\127.0.0.1\C$` → 접근 거부 → 4648 · 4624 유형 3 | 4648 Subject/Target, 4624 NTLM 대조 |
| 3.3 | 경보와 보관 기록 | 4648이 alerts에 있는지 archives에 있는지 | 경보 없음과 미수집 구분 |
| 3.4 | 다른 이름으로 나가는 로그온(유형 9) | LogonUserW fakeadmin/CORP → 4624 유형 9 · 4672 | Network Account Name 대조 |
| 3.5 | 경보 수준과 실제 위험 | 92213(15) Add-Type DLL | 수준과 판단 구분 |
| 3.6 | 계정 생성과 관리자 그룹 | book2_ch03 생성 → Administrators 추가 → 제거 → 삭제 | 4720 · 4738 · 4732 · 4733 · 4726, SID로 잇기 |
| 3.7 | 감사 정책 변경 | Logon 성공 감사 끄고 바로 켜기 | 4719 두 건, Success removed/added |
| 3.8 | 원상복구 | victim 삭제, 연결 · 변수 정리, 감사 정책 · Defender 확인 | 점검표 |
| 정리 | 핵심 정리 · 확인 문제 · 해설 · 참고 자료 | — | — |

## 실측한 경보(2026-12-06 20:28 KST, UTC 11:28)

| 이벤트 | RecordId | 규칙(수준) |
|---|---|---|
| 4624 유형 9 | 2481 | 67022(3) Non network or service local logon |
| 4672 | 2482 | 67028(3) |
| 4634 | 2483 | 67023(3) |
| 4728 · 4729 | 2484 · 2491 | 60160(5) Domain Users Group Changed |
| 4720 | 2485 | 60109(8) |
| 4738 | 2486 | 60110(8) |
| 4732 · 4733 | 2487 · 2489 | 60154(12) Administrators Group Changed |
| 4726 | 2492 | 60111(8) |
| 4719 ×2 | 2493 · 2494 | 60112(8) |
| Sysmon 11 ×3 (Add-Type) | 17785 · 17786 · 17794 | 92213(15) |
| Sysmon 1 net.exe | 17779 등 | 92037(3) · 92033(3) |
