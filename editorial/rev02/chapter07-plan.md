# REV02 7장 계획 — 로그 삭제와 보호 기능의 대응

## REV01에서 바꾼 것

- REV01 7장의 구성(원본 로그와 중앙 수집, 1102 · 104, EVTX 사본과 해시, Defender 탐지와 조치, 보호 설정 변경, 원상복구)을 유지했다.
- 로그 삭제는 실제로 한다(Application → System 104, Security → 1102). 지우기 전에 wevtutil epl로 사본과 SHA-256을 먼저 남긴다.
- 지운 프로세스를 1102의 ClientProcessId와 Sysmon 1(wevtutil cl Security, 25138)로 잇는 내용을 새로 넣었다.
- Core archives에 지우기 전 Security 기록(3776)이 남은 것을 siem 셸에서 확인한다.
- Defender는 끄지 않는다(2권 결정). EICAR 문자열은 두 변수로 나눠 원고 · 명령 파일이 백신에 걸리지 않게 했다. 1116(Not Applicable) → 21초 → 1117(Quarantine)를 실측으로 보인다.
- 보호 설정 변경은 기존 5007(MAPS 실패 시각 갱신)을 읽는다. 5001은 끄지 않았으므로 Wazuh 규칙 표로만 보인다.

## 절 구성

| 절 | 내용 | 명령 · 검색 | 화면 · 도식 |
|---|---|---|---|
| 7.1 | 로그 크기 · 기록 수, 수집 채널, Defender 상태, $start · $dir | C07-01~03 | 도식 7-1 |
| 7.2 | EVTX 내보내기, SHA-256, 사본 확인 | C07-04~06 | |
| 7.3 | wevtutil cl, 1102 · 104, UserData, Sysmon 1, 63103 · 63104, archives | C07-07~11, Q07-01 | 화면 7-1~7-4, 도식 7-2 · 7-3 |
| 7.4 | EICAR, 1116 · 1117, Get-MpThreatDetection, 62123 · 62124 | C07-12~14, Q07-02 | 화면 7-5~7-8, 도식 7-4 |
| 7.5 | 5007 Message, 5000/5001 등 없음, ExclusionPath | C07-15~16 | |
| 7.6 | 경보 아홉 건, 기록 표 | Q07-03 | 화면 7-9 |
| 7.7 | 폴더 삭제, 센서 · Defender 확인 | C07-17 | |

## 영상(WL07)

- 강의 7 "로그 삭제와 보호 기능의 대응". 핵심 한 줄: 지운 것은 원본 하나다.
- 화면: Windows PowerShell(C07-09 1102 XML · C07-10 Sysmon 1 · C07-13 1116/1117 조회), Discover(Q07-01 · Q07-02 · Q07-03).
