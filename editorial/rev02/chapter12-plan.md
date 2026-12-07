# REV02 12장 계획

- REV01 12장(합성 45,199문서 · 217 IP, 강사 적재)을 현재 Core에 실제로 쌓인 경보로 다시 쓴다. 합성 자료를 만들거나 적재하지 않는다.
- 실습: 기간 고정(2026-11-28 00:00 ~ 12-07 22:00 KST) → 공격 단말 주소를 네 필드로 찾기(152건) → 주소가 바뀌는 곳에서 계정 · 이름으로 피벗(office-pc01 5715 → Windows 10.20.70.21 → workstation attacker) → Dev Tools 집계(_count, terms, cardinality, date_histogram) → 10장 무차별 대입의 간격.
- Dev Tools 요청은 Dashboard의 콘솔(Core WAF 경유)로 보낸다. 범위 검색(range)은 JSON 본문이라 Discover의 DQL 범위 검색과 달리 막히지 않는다(실측).
- Core 변경 없음. 실습이 남기는 상태 없음. 읽기만 한다.
- 화면 10장(Discover 4, Dev Tools 6), 도식 3장. 요청 원문과 응답은 examples/rev02/chapter12/.
- 영상: WL12 강의편 + W12 실습편.
