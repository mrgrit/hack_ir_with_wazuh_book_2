"""Values measured on the xoc-core VM (192.168.0.37) on 2026-12-05 for REV02 chapter 1.
Source runs: clean Windows reinstall 13:09-13:38 UTC with xocrange 6625b74's scripts/office-win.sh,
PowerShell outputs 14:28-14:34 UTC, Manager archives/alerts read the same evening."""
from rev02_common import table

RELEASE = 'xocrange-core-20261205-6625b74'
RELEASE_TAG = 'core-20261205-6625b74'
RELEASE_SHA = 'f7fe7ea6b577859b1cbf43ce7f8b91bc2dd308289a053e21f12174f608966773'

# sudo xoc windows install (long lines shortened with …)
WIN_INSTALL_OUTPUT = r'''[13:09:43] 1/9 Preflight
kvm ok, office 10.20.70.0/24, Manager up, memory …
Manager Wazuh 4.14.10

[13:09:43] 3/9 Agent key for office-win01 (…)
   ID: 002, Name: office-win01, IP: any, Active
…
[13:09:45] 6/9 Container xoc-windows01 (…)
started

[13:09:45] 7/9 Waiting for download and unattended setup …
  ❯ Downloading Windows 11 Enterprise (Evaluation)...
  [2026-12-05 13:36:50Z] msiexec exit 0
  [2026-12-05 13:36:53Z] Sysmon64.exe signature Valid …
  [2026-12-05 13:36:56Z] sysmon install exit 0
  [2026-12-05 13:36:57Z] script block logging on
  [2026-12-05 13:36:57Z] clock: RTC as UTC, time zone
                         Korea Standard Time
  [2026-12-05 13:36:57Z] localfile: Application, …
  [2026-12-05 13:36:59Z] WazuhSvc Running, Sysmon64 Running

[13:37:18] 8/9 Office network 10.20.70.10 via 10.20.70.1
default via 10.20.70.1 dev eth0

[13:38:18] 9/9 Agent office-win01 -> Manager 10.20.32.100:1514
   ID: 002, Name: office-win01, IP: any, Active

Windows practice PC is ready.'''

WIN_STATUS_OUTPUT = r'''xoc-windows01  Up About an hour
networks: xoc-core-security-path_office
default via 10.20.70.1 dev eth0
setup: done
   ID: 002, Name: office-win01, IP: any, Active
{
  "windows": "status",
  "status": "ok"
}'''

WIN_FIRST_ALERT_RESULT = ('Windows 실습 PC의 경보만 나온다. 설치 직후에는 Windows가 처음 시작될 때 하는 작업이 규칙과 일치해 경보가 '
 '여러 건 생긴다. rule.id, rule.level, rule.description을 열로 추가해 읽는다.')

# Alerts with agent.name office-win01, 13:38:43-14:13:41 UTC (before any learner action): 98 alerts, levels 3-12.
WIN_FIRST_ALERTS = table(['rule.id','수준','rule.description(요약)','건수'],[
 ['92307','3','레지스트리에 새 서비스 등록 흔적','25'],
 ['92205','9','PowerShell이 Windows 폴더에 실행 파일 생성','13'],
 ['92021','3','PowerShell로 파일·디렉터리 삭제','9'],
 ['92066','4','SecEdit.exe를 PowerShell이 실행','9'],
 ['91816','4','PowerShell 스크립트가 환경 변수 조회','9'],
 ['62154','5','Defender 설정 변경','6']],[18,12,77,20])
