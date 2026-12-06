# REV02 1장 구성안 — Windows 실습 PC와 이벤트 로그

작성 2026-12-05. REV01 1장(kt66 기준)을 xOC Range Core 기준으로 다시 짠다. 문체·조판·명령 번호는 1권 REV05를 따른다(`c()` 명령 C01-nn, `q()` 검색 Q01-nn, 상자 field·blind).

## 책 전체에서 설치를 두는 자리

| 위치 | 내용 | 읽는 사람 |
|---|---|---|
| 일러두기 | 1권과의 관계, 실습 환경 한 장 그림, "Core가 없으면 부록 A부터" | 모두 |
| 1.1 시작 전 점검 | 갈림길 표 + Core 점검 명령 3~4개 + Core 업데이트 | 모두 |
| 1.2~1.5 | Windows 실습 PC 추가(중첩 가상화 → 스크립트 → 확인) | 모두 |
| 부록 A | xOC Range Core 설치(1권 1.2~1.9 + 부록 A.1~A.6을 현재 판으로) | 1권이 없는 사람 |
| 부록 B | Windows가 안 뜰 때(KVM·다운로드·설치 멈춤·에이전트 미연결) | 필요한 사람 |

1권 독자는 1.1의 점검만 통과하면 부록 A를 넘긴다. 부록 A의 끝은 "1.1로 돌아간다"로 맺는다.

## 1장 절 구성

| 절 | 제목(가안) | 독자가 하는 일 | 완료 기준 | 실측 필요 |
|---|---|---|---|---|
| 도입 | 학습 목표 · 준비와 완료 기준 | — | — | — |
| 1.1 | 시작 전 점검 | Core 버전·서비스·에이전트 목록 확인, 갈림길(있음/없음), Core 업데이트 | office-pc01 Active, 대시보드 접속 | Core 업데이트 절차(재부팅 후 에이전트 결함 수정 판) |
| 1.2 | xOC Range에서 Windows 실습 PC의 위치 | 구성도 읽기: PC → VMware → Core VM → 컨테이너 → KVM → Windows, 업무망 10.20.70.10, IPS, Manager 1514 | 경로를 그림으로 설명할 수 있음 | — |
| 1.3 | 중첩 가상화 켜기 | 호스트 메모리 무결성·하이퍼바이저 끄기, VMware VT-x 옵션, Core에서 `/dev/kvm` 확인 | `/dev/kvm`·`kvm_intel` 확인 | 오늘 겪은 경고 두 개(VT-x/EPT not supported, Module 'HV' power on failed) 화면 |
| 1.4 | Windows 설치하기 | 단계 표 읽기, `sudo xoc windows install` 실행, 출력 9단계 읽기, `sudo xoc windows status`로 진행 보기 | `Windows practice PC is ready.` | 설치 소요 시간(실측 약 25분), 출력 원문 |
| 1.5 | 설치 결과 확인 | `status`, Manager `agent_control -l`, Discover에서 `agent.name: office-win01` 첫 경보 | office-win01 Active, 경보 1건 이상 | 첫 경보의 규칙 번호 |
| 1.6 | Windows에 접속하기 | Core 화면 → 데이터센터 4층 "업무 PC 자리" → "Windows 화면 열기", 관리자 PowerShell 열기, 컴퓨터 이름·시간대 확인 | `hostname`=OFFICE-WIN01 | 화면 캡처, 화면 접속이 남기는 로그온 유형 |
| 1.7 | 이벤트 채널과 이벤트 한 건 | REV01 1.2 재구성: 채널 준비 상태, 로그온 감사, 4624 한 건, XML 필드, Sysmon 1 한 건, PID 두 종류 | EventRecordID·필드를 사건 노트에 기록 | 모든 출력 실측 |
| 1.8 | 에이전트가 읽는 채널 | REV01 1.3: `ossec.conf` localfile(스크립트가 넣은 Sysmon·PowerShell·Defender), `ossec.log` 끝 | 세 채널 location 확인 | 실측 |
| 1.9 | 원본과 경보 대조 | REV01 1.5: 기록 번호로 Discover 좁히기, alerts와 archives 구분 | 원본 한 건 = 경보 한 건 대조 | Q01 검색 실측, Core의 archives 사용 여부 |
| 1.10 | 기준 상태 남기기 | Windows 디스크 위치, Core VM 스냅샷 시점, 사건 노트 | 스냅샷 1개 | — |
| 정리 | 핵심 정리 · 확인 문제 · 해설 · 참고 자료 | — | — | — |

## REV01에서 바꾸는 것

- kt66 이름(kt66-windows-user·console, kt66-siem, windows-user 에이전트) → Core 이름(xoc-windows01 컨테이너, xoc-core-security-path-siem-1, office-win01 에이전트, OFFICE-WIN01).
- 컨테이너 작업은 `sudo docker exec -it <이름> /bin/bash`로 들어가 `exit`로 나온다(1권 규칙 유지).
- REV01의 "확인한 환경에서는 …" 출력은 새 Core에서 다시 실측한다. 실측 전에는 쓰지 않는다.
- 문체: 1권 REV05와 같은 짧은 한다체, 목적 → 실행 → 확인, 상자로 실측 차이 표시.

## 정한 것(2026-12-05, 소유자)

- Windows 실습 계정: 이미지 기본 계정(`Docker` / 암호 `admin`)을 그대로 쓴다. 업무망 안에서만 쓰는 실습용 계정이라고 책에 적는다.
- 1.6의 기본 접속 방법: Core 화면의 "Windows 화면 열기"(브라우저). 원격 데스크톱(RDP, 로그온 유형 10)은 해당 로그온 실습 장에서 따로 다룬다.
- Core 업데이트: 릴리스 파일 배포. 공개 위치에 버전별 압축 파일을 올리고, 책에는 받기 → 풀기 → `sudo xoc update --source <폴더>`를 싣는다.
  배포 위치와 파일 형식은 xocrange 쪽에서 정해야 한다(아직 없음).
- Microsoft Defender(2026-12-06): 모든 실습에서 켠 채로 둔다. Defender가 막는 실습은 장마다 정한다. 차단을 관찰 결과(1116·1117, Wazuh 경보)로 쓰거나, 그 장에서 실시간 보호를 끄는 절차·5001 확인·원상복구를 명시한다. 변조 방지(Tamper Protection) 상태와 끄는 명령의 동작은 해당 장을 쓸 때 실측한다.
- 영상 목소리: Microsoft 신경망 목소리 `ko-KR-InJoonNeural`(edge-tts, 무료). HI1의 장면 구성·연출·자막 방식은 그대로 따른다.

## 문체 원칙(소유자, 2026-12-05)

- AI 말투를 없애는 것이 가장 중요하다.
- 공학서적처럼 짧고 잘 읽히는 문장. 현장에서 쓰는 공식 용어만 쓴다(Microsoft·Wazuh·Sysmon·MITRE ATT&CK 표기). 용어를 지어내지 않는다.
- 도식·이미지(실제 Core 화면 캡처)·표를 적극 쓴다.
- 쓸데없는 비유, 문학적 반전, 수사적 기교를 쓰지 않는다.
