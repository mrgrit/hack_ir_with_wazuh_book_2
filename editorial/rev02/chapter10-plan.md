# REV02 10장 계획 — 수집 장애와 자동 대응

## REV01에서 바꾼 것

- REV01은 kt66의 fw · bastion에서 과거 503 · 504 · 506 기록과 다른 날의 firewall-drop 기록을 옮겼다. REV02는 Core(e35bea5)에서 같은 날 직접 만든 기록만 쓴다.
- 수집 장애는 Windows 실습 PC(office-win01)에서 정상 중지(Stop-Service)와 비정상 종료(Stop-Process)를 나눠 잰다. 멈춘 동안 생긴 Security 기록(4719 4046)이 수집되지 않는다는 것을 기록 번호의 빈칸으로 보인다.
- 자동 대응은 Core에 들어 있는 설정(5712 · 5763 → firewall-drop, local, 180초)을 그대로 쓴다. 공격 단말의 Hydra로 office-pc01에 5712를 만들고, iptables와 active-responses.log로 차단 · 해제를 확인한다.
- office-pc01은 active-responses.log를 수집하지 않아 651 · 652 경보가 없다. REV01의 651 · 652 검색은 빼고, 대상 PC에서 확인하는 방법으로 바꿨다.
- Core를 바꾸지 않았다.

## 절 구성

| 절 | 내용 | 명령 · 검색 | 화면 · 도식 |
|---|---|---|---|
| 10.1 | agent_control, 끊김 · 대응 설정, notify_time, qfailure | C10-01~04 | 도식 10-1 |
| 10.2 | Stop-Service, Disconnected, 4719 4046, Start-Service, 506 · 503, 빈칸 | C10-05~09, Q10-01~02 | 화면 10-1 · 10-2 |
| 10.3 | Stop-Process, 7034, Active 유지, 504 | C10-10~12, Q10-03 | 화면 10-3 · 10-4, 도식 10-2 |
| 10.4 | iptables, Hydra, 연결 시험, DROP · add, 5710 · 5712 · 5758, 해제 | C10-13~18, Q10-04 | 화면 10-5, 도식 10-3 |
| 10.5 | 자동 대응의 위험 표 | | |
| 10.6 | 공격 단말 파일 지우기, 서비스 · 감사 확인, 경보 한눈에 | C10-19~20, Q10-05 | 화면 10-6 |

## 영상(WL10)

- 강의 10 "수집 장애와 자동 대응". 핵심 한 줄: 조용함은 정상의 증거가 아니다.
