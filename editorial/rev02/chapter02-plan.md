# REV02 2장 구성안 — 로그온 실패와 원격 접속

작성 2026-12-06. REV01 2장(kt66, 실습 31~34)을 xOC Range Core 기준으로 다시 짠다. 문체·명령 번호는 1장과 같다(C02-nn, Q02-nn).

## Core에서 확인한 경로 (2026-12-06, 192.168.0.37, 릴리스 core-20261206-ba83da1)

| 출발 | 목적지 | 결과 | 근거 |
|---|---|---|---|
| 공격 단말 10.20.30.202 | Windows 10.20.70.10:3389 | 막힘(시간 초과) | 방화벽 forward 정책 drop. 외부망 → 업무망은 office-pc01 SSH(10.20.30.1:2222 → 10.20.70.21:22)만 넘긴다 |
| office-pc01 10.20.70.21 | Windows 10.20.70.10:3389 | 열림 | 같은 업무망(10.20.70.0/24). 방화벽·IPS를 지나지 않는다 |
| office-pc01 sshd | — | `AllowTcpForwarding yes`, `PermitOpen any` | SSH 로컬 포트 포워딩 가능 |
| 공격 단말 도구 | — | Hydra 9.6 있음. xfreerdp·Xvfb 없음. 인터넷 없음 | attacker 이미지(ADR 0013) |

## 정한 것(2026-12-06, 소유자)

- 공격 경로: 공격 단말 → office-pc01(1권에서 장악한 업무용 리눅스 PC, 계정 student) → Windows. 공격 단말에서 `ssh -L`로 office-pc01을 거치는 터널을 열고 Hydra는 공격 단말에서 실행한다. Windows 4625의 원본 주소는 office-pc01(10.20.70.21)로 예상한다(실측 전).
- RDP 클라이언트: 공격 단말 이미지에 FreeRDP(`freerdp3-x11`, 명령 `xfreerdp3`)와 Xvfb(`xvfb-run`)를 추가한다. xocrange Core 변경 → main → 릴리스 → Core 업데이트 순서. Ubuntu 26.04 후보 버전 freerdp3-x11 3.33.1, xvfb 21.1.22(Core VM `apt-cache policy`).
- 계정 잠금 정책: 실습 시작 전 원래 값을 기록하고 `net.exe accounts`로 임계값 5회·잠금 기간 1분·초기화 1분으로 바꾼다. 장 끝에서 기록한 원래 값으로 원상복구한다.
- Defender: 켠 채로 둔다. RDP 인증 실패는 Defender가 막는 동작이 아니다. 실측에서 1116·1117이 나오면 그때 다룬다.

## 2장 절 구성(가안)

| 절 | 제목(가안) | 독자가 하는 일 | 완료 기준 |
|---|---|---|---|
| 도입 | 학습 목표 · 준비와 완료 기준 | — | — |
| 2.1 | 실습 경로와 조사 위치 | 도식: 공격 단말 → 방화벽 2222 → office-pc01 → Windows 3389. 원본 주소(IpAddress)와 agent.ip 구분 | 경로를 그림으로 설명 |
| 2.2 | 실습 계정과 정책 준비 | Windows: victim 계정 만들기(4720·4732), Remote Desktop Users, 감사 정책 확인, 잠금 정책 기록 후 5·1·1 | Lockout False, 정책 5·1·1 |
| 2.3 | 공격 단말에서 터널 열기 | `ssh -L 13389:10.20.70.10:3389 -p 2222 student@10.20.30.1`, 별도 셸에서 포트 확인 | 터널로 3389 응답 |
| 2.4 | 실습 31 · 잘못된 암호 | Hydra 틀린 암호 2개 → 이벤트 뷰어 4625(GUI 먼저) → PowerShell → Discover | Status·SubStatus·IpAddress 대조 |
| 2.5 | 실습 32 · 존재하지 않는 계정 | 없는 이름 3개 → 0xc0000064 | 계정 부재와 암호 오류 구분 |
| 2.6 | 실습 33 · 계정 잠금 | 틀린 암호 5개 → Lockout True, 4740 → 1분 뒤 해제 | 4740 대상·호출자 필드 대조 |
| 2.7 | 실습 34 · 원격 대화형 로그온 | `xfreerdp3`로 victim 로그온(Xvfb, 시간 제한) → 4624 유형 10 → 같은 LogonId의 4634 | 유형 10과 출발지 확인 |
| 2.8 | 두 에이전트의 기록 잇기 | office-pc01의 sshd 로그인(1권)과 Windows 4625·4624를 시간순으로 연결 | 시간표 한 장 |
| 2.9 | 원상복구 | 세션 로그오프, 터널 종료, 목록 파일 삭제, 잠금 정책 원래 값, victim 계정 처리 | 점검표 |
| 정리 | 핵심 정리 · 확인 문제 · 해설 · 참고 자료 | — | — |

## REV01에서 바꾸는 것

- kt66 이름 → Core 이름(xoc-core-security-path-attacker-1, office-pc01, office-win01, OFFICE-WIN01).
- REV01의 원본 주소 10.20.30.202(공격 단말이 같은 경로로 바로 접속) → office-pc01 경유. 원본 주소와 실제 공격자 위치가 다른 사례로 쓴다.
- REV01은 kt66 준비 스크립트가 victim과 5·1·1 정책을 미리 만들었다. Core의 `office-win.sh`는 둘 다 만들지 않으므로 2.2에서 독자가 만든다.
- `xfreerdp`(FreeRDP 2) → `xfreerdp3`(FreeRDP 3). 옵션 표기 실측 후 쓴다.
- GUI 우선: 4625·4740·4624는 이벤트 뷰어(필터 → General → Details)로 먼저 찾고 PowerShell은 두 번째 방법.

## 실측할 것

- Windows 기본 잠금 정책(`net.exe accounts`), 감사 정책(Logon·Account Lockout·User Account Management), RDP 사용 여부와 NLA.
- 터널 경유 4625의 IpAddress·WorkstationName·LogonType·Status·SubStatus.
- 4740의 Caller Computer Name이 무엇으로 찍히는지(REV01: TargetDomainName 요소).
- Wazuh 규칙: 4625 → 60122, 4740 → ?, 4624 유형 10 → ?, victim 생성 4720 → ?.
- office-pc01 쪽: 터널을 연 SSH 로그인 경보(5715 등)와 시각.
- FreeRDP 3 + Xvfb로 4624 유형 10이 생기는지, 세션 정리(quser·logoff).

## 결정 (2026-12-06, 소유자)

- victim 계정은 2장 끝에서 지우지 않고 3장용으로 남긴다. 2.9 원상복구 점검표에는 "victim은 3장에서 다시 쓴다"고 쓰고, 삭제 명령은 3장 끝(또는 부록)에 둔다.
