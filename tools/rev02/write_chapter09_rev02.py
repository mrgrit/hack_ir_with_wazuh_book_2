"""REV02 chapter 9 (book 2): host anomalies and file verdicts. Every output quoted here was measured on the xoc-core VM
(192.168.0.37, release xocrange-core-20261206-d88013b, 2026-12-07 04:59~05:07 KST). Measurements are in
editorial/rev02/chapter09-measure.md, the plan in chapter09-plan.md."""
from rev02_common import *
b=Chapter(9,'호스트 이상과 파일 판정');c=b.command
fig=lambda name,cap:image(f'assets/figures/rev02/chapter09/{name}.png',cap)
from chapter09_screens import screen, ref
RELEASE='xocrange-core-20261206-d88013b'
WPS='Windows 실습 PC · 관리자 PowerShell';DISC='독자 PC · Discover';SIEM='siem 컨테이너 · 셸'
CONF="'C:\\Program Files (x86)\\ossec-agent\\ossec.conf'"
DEF="'Microsoft-Windows-Windows Defender/Operational'"

b.section('9장  호스트 이상과 파일 판정',
 p('Wazuh 경보에 "악성코드 탐지"라는 글자가 보이면 바로 감염이라고 쓰고 싶어진다. 이 장에서는 그 경보가 무엇을 근거로 났는지 본다. 그리고 파일 하나를 악성이라고, 또는 아니라고 판정하려면 어떤 근거가 필요한지 정리한다.'),
 p('Wazuh 에이전트에는 두 기능이 있다. rootcheck는 정해진 목록의 파일 이름 · 레지스트리 키가 있는지 본다. FIM(File Integrity Monitoring, syscheck)은 감시 폴더의 파일이 생기거나 바뀌거나 지워지면 알린다. 이 장은 해롭지 않은 시험 파일 두 개로 두 경보를 만들고, 해시 · 서명 · Defender 검사 · 만든 프로세스로 판정한다. VirusTotal과 ClamAV는 이 실습망에서 쓰지 않으므로 무엇을 보내고 무엇을 받는지만 확인한다.'),
 h('학습 목표'),ul('에이전트의 rootcheck · FIM 설정과 Manager의 외부 연동 설정을 확인한다.','rootcheck 513이 파일 이름만으로 난다는 것을 시험 파일로 확인한다.','FIM 554의 SHA-256을 Windows의 Get-FileHash와 맞춘다.','크기 · 해시 · 서명 · Defender 검사 · Sysmon 11로 파일을 판정한다.','VirusTotal 연동이 보내는 값과 rootcheck 결과의 한계를 설명한다.'),
 fig('roadmap','도식 9-1. 9장 학습 순서.'),
 h('준비와 완료 기준'),
 table(['항목','내용'],[
 ['실행 위치','Windows 실습 PC의 관리자 PowerShell과 이벤트 뷰어, siem 컨테이너 셸, 독자 PC의 Discover'],
 ['선행 조건','8장을 마쳤다. Core가 '+RELEASE+' 이상이다.'],
 ['소요 시간','약 40분'],
 ['완료 기준','9.6의 점검표를 모두 확인한다.'],
 ['결과가 다를 때','각 절의 "결과가 다를 때"와 부록 B를 따른다.']],[29,98]),
 box('field','이 장은 C:\\Windows\\System32에 빈 파일 하나를, 시작 프로그램 폴더에 한 줄짜리 배치 파일 하나를 만든다. 둘 다 아무 일도 하지 않는다. 9.6에서 지운다. 업무용 PC에서는 하지 않는다. Defender는 켠 채로 둔다.'),
 brk=True,level='chapter')

b.section('9.1  기준값',
 p('1장 1.6과 같이 관리자 PowerShell을 연다. 먼저 에이전트의 rootcheck 설정을 본다.'),
 c("Get-Content "+CONF+" | Select-String -Pattern '<rootcheck>' -Context 0,4 |\n  Select-Object -First 1 | ForEach-Object { $_.Line; $_.Context.PostContext }",'에이전트의 rootcheck 설정을 확인한다.','windows_apps와 windows_malware는 rootcheck가 읽는 목록 파일이다. 에이전트 폴더의 shared 아래에 있다.','아래 다섯 줄이 나온다.',where=WPS),
 code('  <rootcheck>\n    <disabled>no</disabled>\n    <windows_apps>./shared/win_applications_rcl.txt</windows_apps>\n    <windows_malware>./shared/win_malware_rcl.txt</windows_malware>\n  </rootcheck>'),
 p('rootcheck는 에이전트가 시작할 때와 12시간마다 검사한다. win_malware_rcl.txt에는 알려진 악성코드의 파일 이름과 레지스트리 키가 적혀 있다. 예를 들어 Ginwui Backdoor 항목에는 f:%WINDIR%\\Sysnative\\zsyhide.dll이 있다. 파일 내용은 보지 않는다.'),
 c("Get-Content "+CONF+" | Select-String -Pattern 'Startup' | ForEach-Object { $_.Line.Trim() }",'FIM이 시작 프로그램 폴더를 어떻게 감시하는지 본다.','directories는 FIM이 감시하는 폴더이다. realtime="yes"는 바뀌는 즉시 알린다는 뜻이다. ignore는 감시에서 뺀 파일이다.','아래 두 줄이 나온다.',where=WPS),
 code('<directories realtime="yes">%PROGRAMDATA%\\Microsoft\\Windows\\Start Menu\\Programs\\Startup</directories>\n<ignore>%PROGRAMDATA%\\Microsoft\\Windows\\Start Menu\\Programs\\Startup\\desktop.ini</ignore>'),
 p('시작 프로그램 폴더는 로그온할 때 자동으로 실행되는 파일을 두는 곳이다. 4장의 지속화와 같은 목적으로 쓰인다. 그래서 실시간으로 감시한다.'),
 h('Manager의 외부 연동'),
 p('C01-02로 siem 컨테이너 셸에 들어간다.'),
 c("grep -c '<integration>' /var/ossec/etc/ossec.conf\nls /var/ossec/integrations/virustotal*\nexit",'Manager에 외부 연동이 설정되어 있는지 본다.','integration은 경보를 외부 서비스로 보내는 설정이다. virustotal.py는 VirusTotal에 조회하는 스크립트이다.','0과 두 파일 이름이 나온다.',where=SIEM),
 code('0\n/var/ossec/integrations/virustotal\n/var/ossec/integrations/virustotal.py'),
 p('VirusTotal 스크립트는 들어 있지만 설정(integration)이 없어 쓰지 않는다. 이 실습망은 인터넷이 없다. ClamAV는 실습 PC 어디에도 설치되어 있지 않다. Wazuh에는 ClamAV 로그를 읽는 규칙(0320-clam_av_rules.xml)만 있다.'),
 h('결과가 다를 때'),
 p('rootcheck의 disabled가 yes이면 이 장의 9.2 · 9.3 rootcheck 실습을 건너뛰고 FIM만 따라간다.'))

b.section('9.2  시험 파일 두 개',
 box('predict','빈 파일에 악성코드의 이름을 붙이면 Wazuh는 악성코드라고 할까? Defender는 어떻게 판단할까?'),
 c("$t9 = Get-Date\n$m9 = \"$env:WINDIR\\System32\\zsyhide.dll\"\nNew-Item -ItemType File -Path $m9 | Format-List FullName,Length",'System32에 이름만 같은 빈 파일을 만든다.','New-Item -ItemType File은 빈 파일을 만든다. Length 0은 내용이 0바이트라는 뜻이다.','FullName C:\\WINDOWS\\System32\\zsyhide.dll, Length 0이 나온다.',where=WPS),
 c("$f9 = \"$env:ProgramData\\Microsoft\\Windows\\Start Menu\\Programs\\Startup\\book2_ch09.cmd\"\nSet-Content -LiteralPath $f9 -Value '@echo book2 chapter 9' -Encoding ASCII\nGet-FileHash -LiteralPath $f9 -Algorithm SHA256 | Format-List Hash",'시작 프로그램 폴더에 한 줄짜리 배치 파일을 만들고 SHA-256을 계산한다.','@echo는 글자를 화면에 출력하는 명령이다. 이 파일은 그 밖의 일을 하지 않는다.','64자리 해시 하나가 나온다.',where=WPS),
 code('Hash : AA5B37ED868405232887EB2E53E498C3B25087F11586635489761D0B10D6D54F'),
 c("(Get-AuthenticodeSignature -LiteralPath $f9).Status\n(Get-AuthenticodeSignature -LiteralPath $m9).Status\n(Get-AuthenticodeSignature -LiteralPath \"$env:WINDIR\\System32\\whoami.exe\").Status",'세 파일의 디지털 서명 상태를 본다.','Get-AuthenticodeSignature는 파일의 코드 서명을 확인한다. Valid는 서명이 있고 올바르다는 뜻이다.','UnknownError, UnknownError, Valid가 나온다.',where=WPS),
 p('whoami.exe는 Microsoft 서명이 있어 Valid이다. 배치 파일과 빈 파일은 서명을 담을 수 있는 형식이 아니라 UnknownError이다. 서명이 없다는 것만으로 악성이라고 하지 않는다. 반대로 서명이 있다는 것만으로 안전하다고 하지도 않는다.'),
 c("Start-MpScan -ScanType CustomScan -ScanPath $f9\nGet-MpThreatDetection | Where-Object InitialDetectionTime -gt $t9 | Measure-Object | Format-List Count",'Defender로 배치 파일 하나를 검사하고 새 탐지가 있는지 본다.','Start-MpScan -ScanType CustomScan은 지정한 경로만 검사한다. 7장의 Get-MpThreatDetection으로 $t9 뒤의 탐지 수를 센다.','Count : 0이 나온다.',where=WPS),
 c("Restart-Service WazuhSvc\nGet-Service WazuhSvc | Format-Table Name,Status",'에이전트를 다시 시작해 rootcheck 검사를 바로 실행한다.','rootcheck는 에이전트가 시작할 때 검사한다. 8장처럼 SCA 검사도 함께 돈다.','Running이 나온다.',where=WPS),
 h('결과가 다를 때'),
 p('New-Item이 Access is denied를 내면 관리자 PowerShell이 아니다. Count가 0이 아니면 Defender가 무엇을 잡았는지 7장 C07-13처럼 1116을 읽는다.'))

b.section('9.3  Wazuh의 두 경보',
 p('Discover의 시간 범위를 실습 시각부터 2분으로 잡는다. 책의 실행은 04:59~05:01(KST)였다.'),
 c('agent.name:"office-win01" and rule.id:513','rootcheck의 악성코드 경보를 찾는다.','513은 rootcheck 결과 중 Windows Malware로 시작하는 것에서 난다.','한 건이 나온다. 경보를 펼친다.',where=DISC,prefix='Q'),
 screen('discover-513-fields','513 · Windows malware detected의 필드.',110),
 p('513은 수준 9이고 설명은 Windows malware detected.이다. data.title은 Windows Malware: Ginwui Backdoor, data.file은 C:\\WINDOWS\\Sysnative\\zsyhide.dll이다. location은 rootcheck이다. 이 경보에는 크기도 해시도 없다. 0바이트 파일이 목록의 이름과 같다는 것만으로 났다.'),
 box('blind','경로가 System32가 아니라 Sysnative인 것은 Windows 에이전트가 32비트 프로그램이기 때문이다. 32비트 프로그램이 System32를 열면 SysWOW64로 바뀐다. Sysnative는 32비트 프로그램이 64비트 System32를 가리키는 이름이다. 같은 파일이다.'),
 c('agent.name:"office-win01" and rule.id:554','FIM의 파일 추가 경보를 찾는다.','554는 감시 폴더에 새 파일이 생겼을 때 난다.','한 건이 나온다. 경보를 펼친다.',where=DISC,prefix='Q'),
 screen('discover-554-fields','554 · File added to the system의 필드.',110),
 p('554는 수준 5이다. syscheck.path는 시작 프로그램 폴더의 book2_ch09.cmd, mode는 realtime, size_after는 23이다. syscheck.sha256_after는 C09-05의 Get-FileHash와 같다(대소문자만 다르다). FIM 경보에는 크기 · 해시 · 소유자가 함께 온다.'),
 fig('basis','도식 9-2. 두 경보의 근거.'),
 table(['경보','근거','수준','해시'],[
 ['513 rootcheck','이름 · 경로가 목록과 같다','9','없음'],
 ['554 FIM','감시 폴더에 새 파일','5','SHA-256 · MD5 · SHA1']],[30,52,15,30]),
 p('수준이 높은 513은 내용을 보지 않았다. 수준이 낮은 554는 파일을 판정할 근거를 더 많이 준다. 경보 수준은 판정 결과가 아니다.'),
 h('결과가 다를 때'),
 p('513이 없으면 에이전트를 다시 시작한 뒤 1분이 지났는지 본다. 554가 없으면 C09-02의 Startup 줄이 있는지 확인한다.'))

b.section('9.4  파일 판정',
 p('판정은 근거를 모아 내린다. 남은 근거는 두 가지이다. 파일을 만든 프로세스와 Defender 검사 기록이다.'),
 c("Get-WinEvent -FilterHashtable @{ LogName='Microsoft-Windows-Sysmon/Operational'; Id=11; StartTime=$t9 } |\n  Where-Object Message -match 'zsyhide|book2_ch09' | Sort-Object RecordId |\n  ForEach-Object {\n    $d = @{}\n    ([xml]$_.ToXml()).Event.EventData.Data | ForEach-Object { $d[$_.Name] = $_.'#text' }\n    '{0} {1} {2} {3}' -f $_.RecordId,$d.ProcessId,$d.Image,$d.TargetFilename\n  }",'두 파일을 만든 Sysmon 11 기록을 찾는다.','Sysmon 11은 파일 생성 기록이다. Image는 만든 프로그램, TargetFilename은 만든 파일이다.','한 줄이 나온다.',where=WPS),
 code('26437 8688 C:\\WINDOWS\\System32\\WindowsPowerShell\\v1.0\\powershell.exe C:\\ProgramData\\Microsoft\\Windows\\Start Menu\\Programs\\Startup\\book2_ch09.cmd'),
 screen('ev-sysmon11','Sysmon 11 26437 · book2_ch09.cmd 생성.'),
 p('배치 파일은 이 창(PID 8688)이 만들었다. zsyhide.dll의 Sysmon 11은 없다. Sysmon 11은 설정에 정한 경로 · 확장자의 파일 생성만 기록한다. rootcheck가 찾은 파일이 Sysmon에 없을 수 있다. 그때는 파일의 생성 시각(Get-Item의 CreationTime)과 같은 시각의 다른 기록을 찾는다.'),
 c("Get-WinEvent -FilterHashtable @{ LogName="+DEF+"; Id=1000,1001; StartTime=$t9 } |\n  Sort-Object RecordId | Format-Table Id,RecordId,TimeCreated -AutoSize",'C09-07의 Defender 검사 기록을 본다.','1000은 검사 시작, 1001은 검사 완료이다. 탐지가 있으면 1116이 함께 남는다.','두 줄이 나온다. 책의 실행에서는 352 · 353, 04:59:35였다.',where=WPS),
 screen('ev-1001','Defender 1001 353 · 사용자 지정 검사 완료(Custom Scan).'),
 p('1001의 Scan Parameters는 Custom Scan이다. 같은 시각에 1116이 없다. Defender는 이 파일에서 위협을 찾지 못했다. 이 결과는 Defender 서명이 아는 범위 안에서만 의미가 있다. 8장에서 서명은 445일 지나 있었다.'),
 table(['근거','zsyhide.dll','book2_ch09.cmd'],[
 ['Wazuh','513 수준 9','554 수준 5'],
 ['크기','0바이트','23바이트'],
 ['SHA-256','E3B0C442…(빈 파일의 해시)','AA5B37ED…'],
 ['서명','UnknownError','UnknownError'],
 ['Defender','(검사하지 않음)','1001 · 탐지 없음'],
 ['만든 프로세스','Sysmon 11 없음','powershell.exe 8688'],
 ['판정','악성 아님(이름만 같은 빈 파일)','악성 아님(실습 파일)']],[30,49,48]),
 p('E3B0C442로 시작하는 SHA-256은 0바이트 파일이면 어느 PC에서나 같은 값이다. 크기와 해시만으로 zsyhide.dll이 실제 Ginwui Backdoor가 아님을 알 수 있다. 실제 사고에서는 같은 이름의 파일이 수백 KB의 실행 파일이고 서명이 없을 수 있다. 그때 판정은 달라진다.'),
 box('blind','파일을 판정한 뒤에도 남는 질문이 있다. 누가 왜 그 이름으로 파일을 만들었는가. 이름만 흉내 낸 빈 파일이라도 System32에 파일을 쓴 계정은 관리자 권한이 있다. 판정과 별도로 만든 프로세스와 계정을 조사한다.'),
 h('결과가 다를 때'),
 p('C09-09가 아무것도 출력하지 않으면 Sysmon64 서비스가 Running인지 확인한다. 서비스가 돌고 있으면 이 PC의 Sysmon 설정이 시작 프로그램 폴더를 기록하지 않는 것이다.'))

b.section('9.5  VirusTotal과 ClamAV',
 p('이 실습망은 인터넷이 없어 두 기능을 쓰지 않는다. 쓰기 전에 무엇이 오가는지 알아 둔다.'),
 table(['기능','어디서','무엇을 보내고 받나','이 실습망'],[
 ['VirusTotal 연동','Manager','FIM 경보의 md5_after를 보내 검사 결과를 받는다. 악성이면 87105(수준 12)','integration 0개'],
 ['ClamAV','에이전트 PC','clamd가 파일을 검사하고, Wazuh가 그 로그를 읽는다','설치 안 됨'],
 ['Defender','Windows','PC 안에서 파일을 검사한다','켜짐 · 서명 445일']],[24,20,57,26]),
 p('virustotal.py는 경보에 syscheck 블록과 md5_after가 없으면 조회하지 않는다. 그래서 FIM 554는 조회 대상이고 rootcheck 513은 아니다. 파일 자체는 보내지 않고 해시만 보낸다. 해시가 VirusTotal에 없으면 "알려지지 않음"일 뿐 안전하다는 뜻이 아니다.'),
 box('field','업무망에서 VirusTotal 연동을 켜면 감시 폴더에 생긴 모든 파일의 해시가 외부로 나간다. 회사 내부 문서의 해시도 포함된다. 무료 API는 조회 횟수가 제한된다. 켜기 전에 감시 폴더와 정책을 정한다.'))

b.section('9.6  되돌리기와 경보 한눈에',
 c("Remove-Item -LiteralPath $m9,$f9\nTest-Path -LiteralPath $m9,$f9\nRestart-Service WazuhSvc\nGet-Service WazuhSvc,Sysmon64,WinDefend | Format-Table Name,Status",'두 시험 파일을 지우고 에이전트를 다시 시작한다.','Remove-Item은 파일을 지운다. 다시 시작하면 rootcheck가 다시 검사한다.','False 두 개와 세 서비스 Running이 나온다.',where=WPS),
 p('FIM은 지운 것을 553(File deleted, 수준 7)으로 알린다. rootcheck는 다시 검사해도 "없어졌다"는 경보를 내지 않는다. rootcheck 결과는 Manager의 에이전트 데이터베이스에 남는다. siem 컨테이너 셸에서 본다.'),
 c("/var/ossec/framework/python/bin/python3 - <<'EOF'\nimport sqlite3\nc = sqlite3.connect('/var/ossec/queue/db/002.db')\nq = \"select datetime(date_first,'unixepoch'), datetime(date_last,'unixepoch'), substr(log,1,45) from pm_event\"\nfor r in c.execute(q): print(*r)\nEOF\nexit",'office-win01(002)의 rootcheck 결과를 본다.','pm_event는 rootcheck 결과 표이다. date_first는 처음 본 시각, date_last는 마지막으로 본 시각이다(UTC). 002는 office-win01의 에이전트 번호이다(8장 화면 8-1의 office-win01 (002)).','세 줄이 나온다.',where=SIEM),
 code('2026-12-05 11:25:48 2026-12-06 20:07:23 Starting rootcheck scan.\n2026-12-05 11:26:24 2026-12-06 20:07:28 Ending rootcheck scan.\n2026-12-06 19:59:38 2026-12-06 19:59:38 Windows Malware: Ginwui Backdoor {PCI_DSS: 11'),
 p('마지막 검사는 20:07:28(UTC)에 끝났는데 Ginwui 줄의 date_last는 19:59:38이다. 마지막 검사에서는 보이지 않았다는 뜻이다. rootcheck 결과가 남아 있다고 지금도 파일이 있는 것은 아니다. date_last와 마지막 검사 시각을 비교한다.'),
 p('Discover의 시간 범위를 04:59~05:09(KST)로 잡고 이 장의 경보를 모은다.'),
 c('agent.name:"office-win01" and rule.id:(554 or 513 or 553)','이 장의 rootcheck · FIM 경보를 모두 본다.','554 추가, 513 rootcheck, 553 삭제이다.','세 건이 나온다.',where=DISC,prefix='Q'),
 screen('discover-ch9-alerts','9장 실습의 경보 세 건.'),
 table(['시각(KST)','Wazuh','수준','내용'],[
 ['04:59:37','554','5','book2_ch09.cmd 추가 · SHA-256'],
 ['04:59:38','513','9','zsyhide.dll · Ginwui Backdoor 이름'],
 ['05:07:22','553','7','book2_ch09.cmd 삭제']],[24,20,14,69]),
 p('Defender 검사(1000 · 1001)와 Sysmon 11은 경보가 아니었다. 판정 근거는 Windows에서 찾았다.'),
 table(['점검 항목','확인'],[
 ['513 · 554의 시각과 근거를 사건 노트에 적었다',''],
 ['두 파일의 크기 · SHA-256 · 서명 · Defender 결과를 표로 적었다',''],
 ['zsyhide.dll · book2_ch09.cmd 없음',''],
 ['WazuhSvc · Sysmon64 · WinDefend Running',''],
 ['pm_event의 date_last와 마지막 검사 시각을 비교했다','']],[90,37]))

b.section('9장 정리',
 h('핵심 정리'),ul(
 'rootcheck는 목록의 파일 이름 · 레지스트리 키가 있는지 본다. 내용은 보지 않는다.',
 '0바이트 파일도 이름이 같으면 513(수준 9)이 난다. 경보 수준은 판정 결과가 아니다.',
 'FIM 554는 크기 · 해시 · 소유자를 준다. SHA-256을 Get-FileHash와 맞춘다.',
 '판정은 크기 · 해시 · 서명 · Defender 검사 · 만든 프로세스를 모아 내린다.',
 'VirusTotal 연동은 FIM 경보의 MD5만 보낸다. rootcheck 경보는 조회하지 않는다.',
 'rootcheck는 해결 경보가 없다. date_last와 마지막 검사 시각을 비교한다.'),
 h('확인 문제'),ol(
 '513 경보가 났다. 바로 감염으로 보고해도 되는가?',
 '513 경보에서 파일의 해시를 찾을 수 없다. 어디서 구하는가?',
 'SHA-256이 E3B0C442로 시작한다. 이 파일에 대해 무엇을 알 수 있는가?',
 'Defender 검사에서 탐지가 없었다. 안전하다고 판정해도 되는가?',
 'VirusTotal 연동을 켰는데 513 경보에 대한 VirusTotal 결과가 없다. 왜인가?',
 '파일을 지웠는데 rootcheck 결과에 Ginwui 줄이 남아 있다. 파일이 아직 있는가?'),
 h('확인 문제 해설'),ol(
 '안 된다. 513은 이름 · 경로가 목록과 같다는 뜻이다. 크기 · 해시 · 서명 · Defender 결과 · 만든 프로세스를 먼저 확인한다.',
 'Windows에서 Get-FileHash로 계산한다. 그 경로가 FIM 감시 폴더라면 554의 syscheck.sha256_after에도 있다.',
 '0바이트 파일이다. 빈 파일의 SHA-256은 어디서나 같다.',
 '그것만으로는 안 된다. Defender는 서명이 아는 범위에서만 판단하고, 이 PC의 서명은 445일 지났다. 다른 근거와 함께 판단한다.',
 'virustotal.py는 syscheck 블록과 md5_after가 있는 경보만 조회한다. rootcheck 경보에는 해시가 없다.',
 '알 수 없다. date_last가 마지막 검사보다 이르면 마지막 검사에서는 보이지 않은 것이다. Windows에서 Test-Path로 확인한다.'),
 h('더 읽을거리'),
 p('Wazuh rootcheck의 동작과 목록 파일 형식이다.'),
 link('Wazuh 문서 · Rootcheck','https://documentation.wazuh.com/current/user-manual/capabilities/malware-detection/rootkits-behavior-detection.html'),
 p('FIM의 감시 설정과 경보 필드이다.'),
 link('Wazuh 문서 · File integrity monitoring','https://documentation.wazuh.com/current/user-manual/capabilities/file-integrity/index.html'),
 p('VirusTotal 연동의 설정과 동작이다.'),
 link('Wazuh 문서 · VirusTotal integration','https://documentation.wazuh.com/current/user-manual/capabilities/malware-detection/virus-total-integration.html'),
 p('Sysmon 11(FileCreate)의 필드이다.'),
 link('Microsoft Learn · Sysmon','https://learn.microsoft.com/sysinternals/downloads/sysmon'))

b.section('9장 참고 자료',
 h('[1] xOC Range Core 릴리스'),
 p('이 장의 실측에 쓴 Core 릴리스이다. 9장을 위해 Core를 바꾸지 않았다.'),
 link('xOC Range Core 릴리스 · '+RELEASE,'https://github.com/mrgrit/hack_ir_release/releases'),
 h('[2] Wazuh 규칙과 목록'),
 p('513은 0015-ossec_rules.xml, 553 · 554는 0015-ossec_rules.xml의 syscheck 규칙, 87105는 0490-virustotal_rules.xml이다. rootcheck 목록은 siem 컨테이너의 /var/ossec/etc/shared/default/win_malware_rcl.txt이다.'))

if __name__=='__main__':
    b.save()
