# REV02 9장 계획 — 호스트 이상과 파일 판정

## REV01에서 바꾼 것

- REV01은 EICAR 생성 · VirusTotal 활성화 없이 원전 결과를 옮겼다. REV02는 해롭지 않은 시험 파일 두 개로 rootcheck 513과 FIM 554를 실제로 만든다.
- rootcheck는 목록의 이름만 본다는 것을 0바이트 zsyhide.dll로 보인다. 판정은 크기 · SHA-256 · 서명 · Defender 사용자 지정 검사 · Sysmon 11로 한다.
- VirusTotal(인터넷 필요)과 ClamAV(설치 안 됨)는 실행하지 않고, virustotal.py가 보내는 값(md5_after)과 조회 조건을 코드로 확인해 표로 정리했다.
- rootcheck에는 해결 경보가 없다는 점을 pm_event의 date_last로 보인다.

## 절 구성

| 절 | 내용 | 명령 · 검색 | 화면 · 도식 |
|---|---|---|---|
| 9.1 | rootcheck · FIM 설정, integration 0 | C09-01~03 | 도식 9-1 |
| 9.2 | 빈 dll, 배치 파일 · 해시, 서명, Defender 검사, 재시작 | C09-04~08 | |
| 9.3 | 513 · 554 필드, 근거 비교 | Q09-01~02 | 화면 9-1 · 9-2, 도식 9-2 |
| 9.4 | Sysmon 11, Defender 1000/1001, 판정 표 | C09-09~10 | 화면 9-3 · 9-4 |
| 9.5 | VirusTotal · ClamAV · Defender 비교 | | |
| 9.6 | 지우기, 553, pm_event, 경보 세 건, 점검표 | C09-11~12, Q09-03 | 화면 9-5 |

## 영상(WL09)

- 강의 9 "호스트 이상과 파일 판정". 핵심 한 줄: 경보는 신호, 판정은 근거.
