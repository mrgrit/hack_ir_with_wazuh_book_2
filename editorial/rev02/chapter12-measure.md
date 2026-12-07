# REV02 12장 실측

2026-12-07 22:30~23:20 KST, Core 192.168.0.37(릴리스 xocrange-core-20261207-619ddfd). Dashboard(https://192.168.0.37/siem)의 Discover와 Dev Tools 콘솔에서 읽기만 했다. 시간 범위는 모두 2026-11-28 00:00 ~ 2026-12-07 22:00 KST(2026-11-27T15:00Z ~ 12-07T13:00Z).

## 모집단

- wazuh-alerts-* 전체 2,684,294건(Discover · track_total_hits). track_total_hits 없이 검색하면 hits.total은 10000, relation gte.
- 날짜별(Asia/Seoul): 11-28 20,756 · 11-29 39,807 · 11-30~12-04 없음 · 12-05 307,512 · 12-06 1,156,659 · 12-07 1,159,560. 11-30~12-04는 Core가 꺼져 있었다.
- 인덱스는 wazuh-alerts-4.x-2026.12.05 · 06 · 07 세 개(_field_caps). 11-28 · 11-29 경보는 12.05 인덱스에 들어 있다(인덱스 날짜와 경보 시각은 다르다).
- 에이전트: xoc-manager 2,681,817 · office-win01 2,413 · office-pc01 64. 규칙 132종(cardinality).
- terms size 5: 110005 878,943 · 111201 520,564 · 111203 357,801 · 110003 155,261 · 110007 154,808. doc_count_error_upper_bound 340, sum_other_doc_count 616,917.
- 자료형(_field_caps): timestamp date, rule.level long, data.srcip keyword.

## 공격 단말 10.20.30.202

- 네 필드(data.network.source.ip · data.src_ip · data.srcip · data.transaction.remote_address) 152건. Discover DQL과 Dev Tools multi_match _count가 같다.
- 에이전트 xoc-manager 138 · office-pc01 14. 수준 10 1 · 7 20 · 6 3 · 5 13 · 4 1 · 3 114.
- 규칙 17종. terms size 10의 sum_other_doc_count 10, doc_count_error_upper_bound 0. 110001 53 · 110005 21 · 110003 15 · 110008 15 · 110020 14 · 5710 9 · 110007 6 · 119671 3 · 119672 3 · 30411 3 · 31164 2 · 5715 2 · 86601 2 · 31508 1 · 5503 1 · 5712 1 · 5762 1.
- 1시간 묶음(Asia/Seoul, min_doc_count 1): 12-06 15시 6(110020 6, 06:39:55Z~06:40:00Z) · 17시 10(5715 2 · 5762 1 · 110005 4 · 110001 3) · 12-07 05시 60(10장) · 21시 76(11장). 12-06은 일요일, 12-07 05시 · 21시는 평일 업무 시간(09~18시) 밖이다. 152건 모두 업무외.
- 5710 · 5712(office-pc01, data.srcuser book2_nouser) 10건, 2026-12-06T20:41:48.856Z ~ 20:42:06.900Z(05:41:48~05:42:06 KST). 초 단위 간격 0 · 0 · 4 · 4 · 2 · 2 · 2 · 4 · 0. 5712(수준 10)는 20:42:02.859Z.

## 피벗

- office-pc01 5715: 2026-12-06 08:14:02Z(17:14 KST) Accepted password for student from 10.20.30.202 port 51290, 08:42:14Z(17:42) port 50466. 5762 08:41:08Z Connection reset.
- Windows data.win.eventdata.ipAddress:"10.20.70.21" 14건, 08:15:28Z~08:47:27Z(17:15~17:47 KST). 60122 11 · 60204 1 · 92653 1 · 92657 1. workstationName attacker 13 · OFFICE-WIN01 1. 대상 계정 victim 11 · book2_missing_a/b/c 각 1.
- data.win.eventdata.workstationName:"attacker" 13건, 모두 logonType 3(4625 12 · 4624 1).
- data.srcip:"10.20.70.21" 1건(31101, xoc-manager). Windows 기록은 ipAddress 필드에 있다.

## 화면

assets/screens/rev02/chapter12/: discover-all · discover-ip · discover-pc01 · discover-win(Discover), devtools-fieldcaps · count · terms · all-terms · hours · brute(Dev Tools). 응답 원문은 examples/rev02/chapter12/devtools-*.txt.
