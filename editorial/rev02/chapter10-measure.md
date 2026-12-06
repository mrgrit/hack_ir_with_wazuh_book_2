# REV02 10장 실측 — 수집 장애와 자동 대응

- 날짜: 2026-12-07(KST). Core 192.168.0.37, 릴리스 xocrange-core-20261206-e35bea5. 에이전트 office-pc01(001) · office-win01(002).
- Wazuh 시각은 UTC다. 아래 시각은 KST(UTC+9)다.

## 기준값

- Manager ossec.conf `<global>`에 agents_disconnection_time · agents_disconnection_alert_time 없음(기본값). logall_json yes(archives.json 있음).
- Manager 21 · 22행: `<command>` firewall-drop(timeout_allowed yes), `<active-response>` firewall-drop · location local · rules_id 5712,5763 · timeout 180. ossec.log: No IP in the white list for active response.
- office-win01 `<client>`: notify_time 20, time-reconnect 60, auto_restart yes. sc.exe qfailure WazuhSvc: RESET_PERIOD 0, 복구 동작 없음. StartType Automatic.
- office-pc01 에이전트: active-response disabled no. localfile은 auth.log · syslog · netstat뿐(active-responses.log 수집 안 함). iptables -S INPUT: -P INPUT ACCEPT.
- fw: 10.20.30.0/24 → 10.20.30.1:2222 dnat to 10.20.70.21:22. 출발지 주소는 바뀌지 않는다(auth.log에 10.20.30.202).

## 정상 중지(m10b · m10c)

- $t10 05:39:58.9 Stop-Service WazuhSvc → Stopped.
- 506 Wazuh agent stopped. 05:40:00.875(수준 3). agent_control -i 002 Status Disconnected(05:40:02 확인).
- 중지 중 auditpol Process Creation success enable → Security 4719 RecordId 4046 05:39:59.
- 05:40:19.9 Start-Service → Running. 503 Wazuh agent started. 05:40:22.745. 05:41:04 Status Active.
- 4046은 alerts.json · archives.json 어디에도 없음. Security는 4047(4688, systemTime 20:40:19.94)부터 수집. Discover eventRecordID:(4045 or 4046 or 4047 or 4048) → 4047 · 4048 두 건.
- 감사가 켜진 채 재시작되어 SCA 19010(Audit Process Creation failed → passed) 05:40:52, 19005 05:41:03.
- 05:41:2x auditpol success disable → No Auditing.

## 비정상 종료(m10d)

- $k10 05:41:28.3 Stop-Process -Name wazuh-agent -Force → WazuhSvc Stopped. System 7034 RecordId 637 05:41:28 "The Wazuh service terminated unexpectedly. It has done this 1 time(s)."
- 05:41:40~06:06:14 agent_control Status Active(30초 간격 50회). Last keep alive 1796589683(05:41:23).
- 504 Wazuh agent disconnected. 06:09:59.828(수준 3). 죽은 뒤 약 28분 31초, 마지막 연락 뒤 약 28분 37초.
- 07:51 에이전트 목록 화면: Active 1 · Disconnected 1(office-win01 disconnected). 사용량 제한으로 다시 시작이 늦어졌다.
- 07:52:39 Start-Service → Running. 503 07:52:42.017. Status Active. 서비스 세 개 Running, Process Creation No Auditing.
- Stop-Service 정상 중지 때 System 로그에 7036 · 7034 없음(Service Control Manager, Message에 Wazuh). 비정상 종료 때 7034 637만.

## 자동 대응(attacker → office-pc01)

- 공격 단말(student): printf Book2Bad1..10 > pw-ten.txt; timeout 120 hydra -l book2_nouser -P pw-ten.txt -t 1 ssh://10.20.30.1:2222. 05:41:48 시작. [STATUS] 6.00 tries/min, 6 tries in 00:01h, 4 to do, 1 active → 120초에 timeout. hydra.restore 생성.
- 경보(office-pc01): 5503 05:41:48.898(5), 5710 ×9(5, 첫 05:41:48.856), 5712 05:42:02.859(10, firedtimes 1), 5758 05:42:06.900(8), 2502 05:42:06.901(10).
- office-pc01 active-responses.log: 20:42:02 check_keys 10.20.30.202 → continue(5712 경보 전문) → Ended. 20:45:03 delete → Ended. 181초.
- iptables -S: -A INPUT -s 10.20.30.202/32 -j DROP, -A FORWARD -s 10.20.30.202/32 -j DROP. 05:45:16 INPUT ACCEPT만.
- 05:43:56 ssh -p 2222 student@10.20.30.1 → Connection timed out. 05:45:16 이후 연결됨(Host key verification failed = TCP 연결 성공). timeout 5 bash -c '</dev/tcp/10.20.30.1/2222' → 0(풀린 뒤).
- 651 · 652 경보 없음(office-pc01이 active-responses.log를 수집하지 않음).

## 되돌리기

- 공격 단말: rm -f pw-ten.txt hydra.restore. office-pc01 iptables INPUT ACCEPT만.
- Q10-05 6건: 506 05:40:00.875, 503 05:40:22.745, 5712 05:42:02.859, 5758 05:42:06.900, 504 06:09:59.828, 503 07:52:42.017.
