# REV02 11장 실측 기록

- Core 192.168.0.37, 릴리스 xocrange-core-20261206-54bb7b2. 2026-12-07 21:12~21:40 KST. Core 변경 없음.
- 실습 실행은 그대로 W11 실습편 원본으로 녹화했다(xocrange-videos `HI2-W11-network-sensor-trace/raw/core.mp4`, 12:18 UTC).

## 11.1 센서
- ips 컨테이너: Suricata 8.0.3, `suricata -c /run/xoc-suricata.yaml -q 0 --runmode workers`(NFQUEUE 인라인).
- 규칙: /etc/xoc/probe.rules의 drop 한 줄(sid 1000001, X-Xoc-Probe: ips-block). /var/lib/xoc-console/current.conf 비어 있음.
- `nft list ruleset | grep -c 'queue to 0'` → 10(다섯 흐름 × 양방향).
- eve.json은 alert만 기록.

## 11.2~11.3 요청 세 개(공격 단말 10.20.30.202 → 10.20.32.80:8080)
| 요청 | data.timestamp(UTC) | curl | 경보(Wazuh 시각) |
|---|---|---|---|
| 1 정상 | 12:18:34.305 | 200 0.002280 | 12:18:39 110001 · 110003 × 2(920350) · 110005 · 110007(200) · 110008 · 119671 = 7 |
| 2 IPS 표식 | 12:18:46.017 | 000 5.003122 | 12:18:50 110001 · 110020(suricata, 1000001) · 110005 · 86601 = 4 |
| 3 SQL 삽입 | 12:19:03.744 | 403 0.001816 | 12:19:06 110001 · 110003 × 3(980130 · 942100 · 920350) · 110020 × 2(modsecurity, 949110) · 110005 · 110007(403) · 110008 × 4 · 119672 · 30411 · 31164 = 15 |
- 네 필드 IP 검색(21:18:20~21:19:15 KST) 26건. 차단 · 공격 판정 rule.id 검색 7건.
- eve.json의 10.20.30.202 줄 2개(21:12 시험 1 + 실측 1). 마지막 줄 action blocked.
- 출발지 필드: C1 data.network.source.ip, Suricata 원본 data.src_ip, Apache 원본 data.srcip, ModSecurity JSON data.transaction.remote_address.

## 11.4 ATT&CK
- 31164(수준 6) T1190 · T1055, 30411(수준 7) T1083.
- 하루(12-06 21:20 ~ 12-07 21:20 KST) rule.mitre.id 있는 경보 670건. 전술 Discovery 215 · Execution 212 · Command and Control 168 · Defense Evasion 94.
- 30411 99건: 172.18.0.1(949110)과 10.20.30.10(1000002), 80710 묶음과 같은 시각.

## 11.5 일일 고위험
- `rule.level >= 10`은 Search Error(Dashboard 앞 WAF, 1권 3.8). `rule.level:(10 or … 15)` 474건.
- 80710 420(qemu · veth, 52건 × 8 + 4), 92058 21(매시 30분 svchost → sdbinst.exe), 31151 8(172.18.0.1), 31163 5(192.168.0.143), 92213 8 · 91809 3 · 92057 2 · 92900 2 · 92041 · 60179 · 62123 각 1, 5712 · 2502 각 1. 80710 제외 54건.
