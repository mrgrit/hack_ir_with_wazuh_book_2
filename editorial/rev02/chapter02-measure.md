# REV02 2장 실측 기록

저자용 기록이다. 본문과 캡션에는 넣지 않는다. 시각은 UTC(괄호 안은 KST).
Core 192.168.0.37, 릴리스 `xocrange-core-20261206-dcfb9f6`. Windows 출력 원본은 Core VM `/var/lib/xoc-windows-share/m-out-ch2-*.txt`.

## 실습 전 기준값 (06:57, 15:57 KST)

| 항목 | 값 |
|---|---|
| 잠금 정책(`net.exe accounts`) | 임계값 10, 기간 10분, 관찰 10분 |
| 감사 정책 | Logon 성공·실패, Account Lockout 성공, User Account Management 성공, Security Group Management 성공 |
| RDP | fDenyTSConnections 0, UserAuthentication 0(NLA 요구 안 함), SecurityLayer 2, 포트 3389 |
| Remote Desktop Users | 비어 있음 |
| 세션 | Docker, console, ID 1, Active |
| Defender | 실시간 보호 켜짐, 변조 방지 켜짐 |

## 준비 (06:58–07:02, 15:58–16:02 KST)

- `New-LocalUser victim`(암호는 Read-Host로 사용자가 입력), `Add-LocalGroupMember -SID S-1-5-32-555`, `net.exe accounts /lockoutwindow:1 /lockoutduration:1 /lockoutthreshold:5`.
- 결과: victim Disabled False, Lockout False. 정책 5·1·1.
- 경보(07:02:37): 4728 → 60160(5), 4720 → 60109(8), 4722 → 60109(8), 4738 ×2 → 60110(8), 4732 Remote Desktop Users → 60179(10).

## 터널 (08:14:01, 17:14 KST)

- 공격 단말 student 셸에서 `ssh -N -L 13389:10.20.70.10:3389 -p 2222 student@10.20.30.1`. 첫 접속에 호스트 키 확인(ED25519) 후 office-pc01 student 암호.
- office-pc01 auth.log: `Accepted password for student from 10.20.30.202 port 51290`. 경보 5715(3)·5501(3), `data.srcip` 10.20.30.202.
- 공격 단말: `127.0.0.1:13389`·`[::1]:13389` LISTEN.
- 첫 시도에서 사용자가 명령을 자기 PC PowerShell에서 실행해 `Connection refused`가 났다. 본문에 "공격 단말 프롬프트(`student@attacker`)에서 실행" 확인 문장을 넣는다.

## 실습 31 · 잘못된 암호 2개 (08:15:26–29)

`hydra -l victim -P pw-two.txt -t 1 rdp://127.0.0.1:13389` (작업 폴더 `~/book2-ch02`). Hydra 출력에 `[WARNING] the rdp module is experimental` 줄이 나온다.

| RecordId | 시각 | Status | SubStatus | LogonType | LogonProcess / Auth | WorkstationName | IpAddress | IpPort |
|---|---|---|---|---|---|---|---|---|
| 2369 | 08:15:26.33 | 0xc000006d | 0xc000006a | 3 | NtLmSsp / NTLM | attacker | 10.20.70.21 | 0 |
| 2370 | 08:15:28.36 | 0xc000006d | 0xc000006a | 3 | NtLmSsp / NTLM | attacker | 10.20.70.21 | 0 |

- 같은 구간 Security 기록: 4625 ×2, 5058 ×1, 5061 ×1.
- NLA를 요구하지 않는 설정이지만 Hydra는 CredSSP(NLA)로 인증해 LogonType 3이 남는다. REV01과 같다.
- IpAddress는 터널 출구인 office-pc01, WorkstationName은 공격 단말의 호스트 이름 `attacker`. 원본 주소와 실제 공격자 위치가 다른 사례이고, 클라이언트가 보낸 이름이 단서로 남는다.
- 경보: 60122(5) ×2, 08:15:28.03·08:15:30.08.

## 실습 32 · 없는 계정 3개 (08:16:10–15)

`hydra -L users-three.txt -p Book2WrongA -t 1 rdp://127.0.0.1:13389` (book2_missing_a·b·c).

- 4625 2371~2373: Status 0xc000006d, SubStatus **0xc0000064**, 유형 3, attacker, 10.20.70.21.
- 경보: 60122(5) ×3. 규칙 설명은 "Unknown user or bad password"로 같다. 구분은 `data.win.eventdata.subStatus`로 한다.

## 실습 33 · 계정 잠금 (08:17:25–34)

관찰 기간(1분)이 지난 뒤 `hydra -l victim -P pw-five.txt -t 1 rdp://127.0.0.1:13389`.

| RecordId | 시각 | 이벤트 |
|---|---|---|
| 2374~2377 | 08:17:25.29–31.37 | 4625 ×4 (0xc000006a) |
| 2378 | 08:17:33.39 | 4740 victim |
| 2379 | 08:17:33.39 | 4625 (5번째) |

- 08:17:51 `Win32_UserAccount` Lockout True.
- 4740: Subject `OFFICE-WIN01$`(S-1-5-18, WORKGROUP, 0x3e7), 대상 victim(SID …-1001), **Caller Computer Name `attacker`**(XML `TargetDomainName`).
- 경보: 60122 ×4, 08:17:31.07에 **60204(10) "Multiple Windows Logon Failures"**(frequency 8, 08:15:28부터 60122 8번째), 08:17:35.12에 **60115(9) "User account locked out"**.

## 실습 34 첫 시도 실패 (08:27:20)

- `xvfb-run -a timeout --signal=INT 60s xfreerdp3 /v:127.0.0.1:13389 /u:victim /from-stdin:force /cert:tofu` → 암호 프롬프트 전에 xfreerdp3가 멈추고 backtrace를 찍었다. Windows에는 기록 없음(4624·4625 0건, Lockout False, 세션 Docker 하나).
- 원인: `timeout`은 명령을 별도 프로세스 그룹(백그라운드)으로 실행한다. 암호 입력을 위해 터미널 에코를 끄려던 xfreerdp3가 SIGTTOU(`Caught signal 'Stopped (tty output)' [22]`)를 받았다. 닫힌 포트(127.0.0.1:1)로 재현했다.
- 해결: `timeout --foreground`. 같은 재현 조건에서 `Password:` 프롬프트가 나오고 정상 종료(backtrace 0줄). 본문 명령은 `--foreground`를 넣고, 옵션 설명에 이유를 한 줄 쓴다.
- REV01은 `/p:'Victim!2026'`를 명령 줄에 써서 이 문제가 없었다. FreeRDP 3은 `/p` 사용 시 "Using /p is insecure" 경고를 낸다. REV02는 `/from-stdin:force`로 프롬프트에서 입력한다.

## 실습 34 두 번째 시도 실패 (08:33:50) — 터널 정지

- `timeout --foreground`로 프롬프트까지 정상, 사용자 암호 입력 08:34:00. Windows에는 victim 기록 없음(08:20 이후 4624 SYSTEM 1건뿐).
- 공격 단말 `ss -tni`: 터널 SSH(10.20.30.202:51290 → 10.20.30.1:2222) Send-Q 92, `lastrcv` 1,050초(08:17:2x 이후 수신 없음), 재전송·backoff 8. office-pc01 쪽은 ESTAB, 큐 0 → 패킷이 office-pc01에 닿지 않는다.
- 원인: IPS(Suricata, NFQUEUE 인라인)의 `flow-timeouts.tcp.established: 600`. 실습 33 뒤 약 17분 동안 터널에 트래픽이 없어 IPS가 흐름을 잊었고, 이후 패킷은 중간 흐름(midstream)으로 처리되어 전달되지 않았다. 커널 conntrack(432000초)·방화벽 규칙·Suricata 경보(eve.json)에는 차단 기록이 없다.
- 웹 터미널의 SSH가 `ServerAliveInterval=30`을 쓰는 것과 같은 이유다. 본문 터널 명령은 `-o ServerAliveInterval=30`을 넣는다.
- Core 쪽 개선 후보(소유자 판단): IPS의 TCP established 시간 제한, 또는 2222 경로의 keepalive 안내. 이번에는 Core를 바꾸지 않는다.
- 정지한 터널(pid 199)과 클라이언트를 08:36에 종료했다.

## 실습 34 · 원격 대화형 로그온 (08:42–08:48)

- 터널 다시 열기(08:42:12): `ssh -f -N -o ExitOnForwardFailure=yes -o ServerAliveInterval=30 -L 13389:10.20.70.10:3389 -p 2222 student@10.20.30.1`. `-f`로 한 탭에서 터널과 RDP를 차례로 실행. office-pc01 5715(3), `data.srcip` 10.20.30.202.
- victim 암호 불일치 2회: 08:42:31(4625 2385), 08:44:07(4625 2387), 둘 다 0xc000006a, 유형 3. 사용자는 계정 생성 때 Victim!2026을 넣었다고 함. 생성 때 Windows 화면(noVNC)에서 친 대문자·느낌표가 다르게 들어갔을 가능성. 확인은 못 함.
- 암호 재지정(08:46:27, Read-Host → `Set-LocalUser -Password`): 4738 → 60110(8). 영숫자만 쓴 값으로 바꿈.
- 본문 반영: victim 암호는 Windows 화면에서 입력하므로 noVNC 키 입력 문제를 피하도록 영문 소문자·숫자 예시를 쓰거나, 4625 0xc000006a가 나오면 암호를 다시 지정하는 "결과가 다를 때" 문단을 둔다.

| RecordId | 시각(KST) | 이벤트 | 내용 |
|---|---|---|---|
| 2391 | 17:47:19.514 | 4624 | victim, 유형 3, LogonId 0x11e62c9, Wks attacker, Ip 10.20.70.21 (NLA 인증) |
| 2393·2395 | 17:47:22 | 4624 | UMFD-2·DWM-2, 유형 2 (세션 2의 시스템 계정) |
| 2402 | 17:47:25.399 | 4648 | victim (명시적 자격 증명) |
| 2403 | 17:47:25.399 | 4624 | **victim, 유형 10, LogonId 0x11f1f19, LogonProcess User32, Auth Negotiate, Wks OFFICE-WIN01, Ip 10.20.70.21, svchost.exe** |
| 2406 | 17:47:57.336 | 4634 | victim, 유형 10, 0x11f1f19 |
| 2407 | 17:47:57.639 | 4634 | victim, 유형 3, 0x11e62c9 |

- 유형 10의 WorkstationName은 대상 자신(OFFICE-WIN01)이다. 공격 단말 이름 `attacker`는 앞선 유형 3(NLA) 기록에만 남는다. 두 기록을 시각(6초 차)과 IpAddress로 잇는다.
- LocalSessionManager/Operational: 41 "Begin session arbitration: User: OFFICE-WIN01\victim Session ID: 2"(17:47:25), 40 "Session 2 has been disconnected, reason code 12"(17:47:57).
- 클라이언트는 90초 제한 전 08:48:08에 끝남. 세션 2는 로그온 32초 뒤 종료. 17:48:28 quser: docker console 1 Active 하나. Docker 콘솔 세션은 끊기지 않았고 남은 victim 세션이 없어 logoff 불필요.
- 경보: 4624 유형 3 → **92657(6) "Successful Remote Logon Detected - User:\victim - NTLM authentication…"**, 4624 유형 10 → **92653(3) "User: WORKGROUP\victim logged using Remote Desktop Connection…"**, 4634 유형 10 → 67023(3), 4634 유형 3 → 60137(3), UMFD·DWM 4624 → 67022(3), 4672 → 67028(3).
- 08:43:03 92200(6) "Scripting file created under Windows Temp" ×2: 측정용 PowerShell 실행 시각과 겹친다. 실습 입력과 무관.

## 원상복구 (08:49, 17:49 KST)

- 공격 단말: 터널 `kill 691`(office-pc01 auth.log 08:49:20 "Received disconnect … disconnected by user", 13389 LISTEN 없음). `~/book2-ch02`의 pw-two.txt·users-three.txt·pw-five.txt 삭제 후 rmdir. FreeRDP 3 `/cert:tofu` 저장 파일은 `~/.config/freerdp/server/127.0.0.1_13389.pem`(REV01 FreeRDP 2의 `known_hosts2`와 다름) — 삭제, 실습 중 생긴 `~/.config` 제거. `ssh-keygen -R "[10.20.30.1]:2222"`(ed25519·rsa 두 줄) 후 `known_hosts.old` 삭제. `known_hosts`는 빈 파일로 남음.
- Windows 잠금 정책: `/lockoutduration:10` → `/lockoutwindow:10` → `/lockoutthreshold:10` 순서로 한 줄씩. 관찰 기간은 잠금 기간보다 길 수 없으므로 기간을 먼저 늘린다. `net.exe accounts` 10·10·10 확인.
- 세션: quser docker console 1 Active 하나.
- victim 계정: 3장용으로 남김(2026-12-06 소유자 결정). Remote Desktop Users 구성원도 그대로.

## 아직 할 것

- Discover 검색식·화면, 이벤트 뷰어 화면.
