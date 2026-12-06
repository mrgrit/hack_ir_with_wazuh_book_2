# REV02 5장 구성안 — PowerShell과 정상 프로그램 악용

작성 2026-12-07. REV01 5장(kt66, -EncodedCommand · IEX · AMSI 문자열 · certutil · 정상 프로그램 이름)을 xOC Range Core 기준으로 다시 짠다. 문체 · 명령 번호는 1~4장과 같다(C05-nn, Q05-nn).

## Core에서 확인한 기준값 (2026-12-07 00:05 KST, 릴리스 core-20261206-d10e5a1)

| 항목 | 값 |
|---|---|
| PowerShell | 5.1.26100.9444, 스크립트 블록 로깅 정책 1, PowerShell/Operational 15 MB |
| 실행 정책 | 다섯 범위 Undefined |
| Defender | 실시간 보호 · 변조 방지 True, MAPS 실패 반복(인터넷 없음) |
| 실습망 | Windows → web 10.20.32.80은 8080만 허용. 80 · 443 막힘 |
| csc.exe | .NET Framework 4 csc 있음 |

## REV01에서 바꾸는 것

- kt66 이름과 URL(`http://10.20.32.80/kt66-lab.ps1`) → `http://10.20.32.80:8080/book2-ch05-lab.ps1`. Core의 IPS가 8080만 허용한다. 파일은 두지 않는다(404).
- AMSI 문자열 실습 → VirtualAlloc 문자열 블록. Defender를 켠 채 AMSI 우회 문자열을 쓰면 실습이 막히거나 탐지가 섞인다(Defender 유지 결정). 대신 PowerShell이 스스로 Warning으로 남기는 동작을 보인다.
- regsvr32 · mshta · rundll32 · bitsadmin 이름 검색은 빼고, 실제로 재현한 certutil -decode와 WINWORD.EXE(위장 · 부모 자식)만 다룬다. 이름 목록 검색은 오탐이 많고 실측 근거가 없다.
- wazuh-archives-* 검색은 쓰지 않는다. 경보 없는 4104는 Manager archives.json에서 찾는다(4장과 같음).
- 다운로드를 웹 서버 쪽(Apache 접근 로그 → 31101)에서도 확인하고 NAT 때문에 주소가 다른 것을 보인다.

## 절 구성

| 절 | 내용 | 명령 · 검색 |
|---|---|---|
| 5.1 | 기준값, 스크립트 블록 로깅, 실행 정책, $dir · $start | C05-01~04 |
| 5.2 | -EncodedCommand, 복원, Sysmon 1과 4104, 92057 · 91809 | C05-05~09, Q05-01 |
| 5.3 | IEX 다운로드 404, Sysmon 3, 91837, web 31101, NAT | C05-10~11, Q05-02~03 |
| 5.4 | -Command { }, 4104 Warning, ProcessId 연결, archives | C05-12~14, Q05-04 |
| 5.5 | certutil -decode, Sysmon 11, 92073 | C05-15~16, Q05-05 |
| 5.6 | WINWORD.EXE 컴파일 · 실행, ProcessGuid, 92217 · 92066 · 92052 | C05-17~20, Q05-06 |
| 5.7 | 경보 한눈에, 잡음 92213 · 62154 | Q05-07 |
| 5.8 | 원상복구 | C05-21~23 |
