# REV02 3장 검토 메모

- 원고 생성 `tools/rev02/write_chapter03_rev02.py`, 화면 순서 `tools/rev02/chapter03_screens.py`, 도식 `diagrams_rev02.chapter03()`.
- DOCX `manuscript/REV02/volume02-chapter03.docx`. Word 쪽수 38, PDF 렌더 44쪽. 화면 16장, 도식 3장, 명령 18개(C03), Discover 검색 6개(Q03).
- 실측 근거는 `chapter03-measure.md`. Core 릴리스 xocrange-core-20261206-3f0692a. 3장을 위해 Core를 바꾸지 않았다.

## REV01 대비

- 실습 35·36(IPC$ · 명시적 자격 증명)을 3.2 한 절로 합쳤다. 현재 계정으로 연 IPC$는 4624를 남기지 않았다.
- 암호를 명령 줄에 쓰지 않는다. `Get-Credential` → `New-PSDrive -Credential`. 소유자가 대화 상자에 victim 암호를 입력했다.
- C$ 접속은 거부되었지만 4624 유형 3은 성공으로 남았다. "인증 성공 ≠ 접근 허용"을 3.2의 핵심으로 썼다.
- 4648은 경보가 없고 archives에만 있다. 3.3을 "경보 없음 · 수집 안 됨 · 기록 안 됨" 구분으로 썼다.
- 유형 9는 빈 암호로 LogonUserW를 불러 만들었다. runas /netonly는 암호 입력이 필요해서 쓰지 않았다.
- 92213(수준 15)을 3.5 사례로 썼다. Add-Type뿐 아니라 PowerShell 시작(__PSScriptPolicyTest)과 Edge 첫 실행에도 났다.
- 실습 37 계정은 `-NoPassword -Disabled`. 4724가 없다. 4728·4729(None 그룹, 60160 "Domain Users Group Changed")를 설명했다.
- victim은 3.8에서 지웠다(2장 결정).

## 원칙 반영 점검

- 한 줄에 명령 하나. 여러 줄 명령은 백틱 · 역슬래시로 이은 한 명령이거나 각 줄이 한 명령이다. C03-02는 쉼표로 이은 한 명령이라 "한 줄로 입력한다"고 적었다.
- GUI 우선: 4648 · 4624 · 4720 · 4732 · 4719를 이벤트 뷰어로 먼저 읽고 PowerShell 표를 두 번째로 둔다.
- 이벤트 뷰어 화면의 Custom Views 항목은 저자의 촬영용 보기라고 본문에 밝혔다.
- 화면에 victim 암호 없음. 감사 정책 · Defender는 3.8에서 기준값과 같음을 확인했다.

## 남은 일

- 이벤트 뷰어 설명 칸 아래쪽(4648 Target Server, 4624 Network Information)은 화면 대신 표로 보였다. noVNC 마우스가 이번 촬영에서 듣지 않았다. 다음 촬영에서 스크롤 화면을 더할 수 있다.
