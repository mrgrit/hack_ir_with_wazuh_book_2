# Windows 실습 PC 추가 (xoc-windows.sh)

2권 실습용 Windows PC를 이미 설치된 xOC Core 안에 한 번에 추가한다. Windows는 Core 안의
`dockurr/windows` 컨테이너가 KVM 가상머신으로 실행한다(kt66과 같은 방식).

## 준비

1. **호스트 PC(Windows)**: Windows 보안 → 장치 보안 → 코어 격리 → 메모리 무결성 **끔**,
   관리자 PowerShell에서 `bcdedit /set hypervisorlaunchtype off`, 재부팅.
   Hyper-V가 켜져 있으면 VMware가 VM 안으로 VT-x를 넘겨주지 못한다.
2. **VMware**: Core VM을 끈 상태에서 설정 → Processors → **Virtualize Intel VT-x/EPT or AMD-V/RVI** 체크.
3. **Core**: 디스크 60 GB 이상, 여유 메모리 4.5 GB 이상. Core 안에서 `ls -l /dev/kvm`이 보여야 한다.

## 실행

Core를 최신으로 업데이트했다면 Core에 같은 스크립트가 들어 있다(xOC Range ADR 0021). 이쪽을 쓰면 설치가 끝난 뒤
Core 화면(데이터센터 4층 "업무 PC 자리", 실습 환경 화면)의 **Windows 화면 열기**로 바로 들어갈 수 있다.

```bash
sudo xoc windows install      # 상태: sudo xoc windows status, 제거: sudo xoc windows remove
```

Core가 그보다 오래되었다면 먼저 Core를 업데이트하는 것이 좋다. 오래된 Core의 설치 프로그램은 Core 밖의 컨테이너가 있으면
업데이트를 거부한다. 이미 이 스크립트로 Windows를 설치했다면 `sudo ./xoc-windows.sh remove`(디스크는 남는다) →
Core 업데이트 → `sudo xoc windows install` 순서로 하면 설치한 Windows를 그대로 다시 켠다.
업데이트할 수 없을 때만 이 폴더의 스크립트를 그대로 쓴다. 화면은 SSH 터널로 연다(`sudo ./xoc-windows.sh viewer`가 명령을 알려 준다).

```bash
sudo ./xoc-windows.sh install
```

| 단계 | 하는 일 |
|---|---|
| 1 | KVM·업무망·Manager·디스크·메모리 점검, Manager의 Wazuh 버전 확인 |
| 2 | `dockurr/windows` 이미지(버전 고정) |
| 3 | `xoc agents enroll`로 에이전트 `office-win01` 등록·키 발급(Core는 원격 등록을 막아 둔다) |
| 4 | Wazuh Windows 에이전트 MSI(SHA-512 검증), Sysmon(Sysinternals 공식 배포본) |
| 5 | Windows 설치 끝에 한 번 실행할 OEM 파일(`install.bat`·`setup.ps1`·`sysmon.xml`) |
| 6 | 컨테이너 실행. ISO 내려받기 때문에 처음에는 인터넷이 되는 기본 망에서 설치 |
| 7 | Microsoft에서 Windows 11 Enterprise 평가판(약 8 GB) 내려받기와 무인 설치 대기(20~40분) |
| 8 | 업무망 `10.20.70.10`으로 옮기고 기본 경로를 IPS `10.20.70.1`로(업무망 → Manager 1514만 허용) |
| 9 | Manager에서 `office-win01`이 Active인지 확인 |

다시 실행해도 된다. 끝난 단계는 건너뛴다. ISO 내려받기는 중간에 멈춰도 이어받는다.

## Windows 안에서 설정되는 것

- Wazuh 에이전트(Manager와 같은 버전) + Core가 발급한 키, 서비스 자동 시작
- Sysmon(Microsoft 서명을 확인한 뒤 설치) + `sysmon.xml`
  - 프로세스 생성 전부(종료는 기록하지 않음), LSASS 접근, 원격 스레드, WMI
  - 네트워크 연결은 powershell·cmd·rundll32 등 공격에 자주 쓰는 프로그램과 사용자 폴더 실행 파일만
  - DNS 질의는 Microsoft·Windows 업데이트 이름을 뺀 나머지
  - 파일 생성은 시작프로그램·작업 스케줄러·Temp·다운로드·스크립트 확장자·`book2`
  - 레지스트리는 Run 키·Winlogon·IFEO·서비스·Defender·LSA·`book2`
- PowerShell 스크립트 블록 로깅(4104)
- 에이전트가 읽는 채널: Sysmon, PowerShell, Windows Defender(Security·System·Application은 기본)
- 컴퓨터 이름 `OFFICE-WIN01`

설치 기록은 Core의 `/var/lib/xoc-windows-share/install.log`에 남는다.

## 그 밖의 명령

```bash
sudo ./xoc-windows.sh status    # 컨테이너·망·경로·에이전트 상태
sudo ./xoc-windows.sh viewer    # 브라우저 화면을 여는 SSH 터널 명령 출력
sudo ./xoc-windows.sh remove    # 컨테이너 제거(Windows 디스크는 /var/lib/xoc-windows에 남음)
```

## 알아 둘 것

- 평가판은 90일 동안 쓸 수 있다. 실행하면 Sysinternals 사용권 조건(`-accepteula`)에 동의한 것으로 본다.
- Windows 계정은 이미지 기본값(사용자 `Docker`, 암호 `admin`)이다. 실습망 밖으로 노출하지 않는다.
- 업무망에서는 인터넷이 막힌다(xOC Core 정책). Windows 업데이트·Defender 정의 업데이트는 일어나지 않는다.
- 브라우저 화면(포트 8006)은 Core와 같은 업무망 안에서만 열린다.
