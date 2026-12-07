"""REV02 chapter 8 (book 2): vulnerabilities and the priority of security settings. Every output quoted here was measured
on the xoc-core VM (192.168.0.37, release xocrange-core-20261206-b295564, 2026-12-07 04:11~04:18 KST). Measurements are in
editorial/rev02/chapter08-measure.md, the plan in chapter08-plan.md."""
from rev02_common import *
b=Chapter(8,'취약점과 보안 설정의 우선순위');c=b.command
fig=lambda name,cap:image(f'assets/figures/rev02/chapter08/{name}.png',cap)
from chapter08_screens import screen, ref
RELEASE='xocrange-core-20261206-b295564'
WPS='Windows 실습 PC · 관리자 PowerShell';DISC='독자 PC · Discover';SIEM='siem 컨테이너 · 셸';DASH='독자 PC · Wazuh 대시보드'
AUD="'HKLM:\\SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\Policies\\System\\Audit'"
EVD="ForEach-Object {\n    $d = @{}\n    ([xml]$_.ToXml()).Event.EventData.Data | ForEach-Object { $d[$_.Name] = $_.'#text' }\n"

b.section('8장  취약점과 보안 설정의 우선순위',
 p('5장부터 7장까지는 침입의 기록을 찾았다. 이 장에서는 반대로 PC의 약한 곳을 먼저 찾는다. 업데이트가 빠졌는지, 보안 설정이 권장값과 다른지 본다.'),
 p('Wazuh에는 두 기능이 있다. 취약점 탐지(Vulnerability Detection)는 설치된 프로그램과 업데이트를 CVE 목록과 비교한다. 보안 설정 점검(SCA, Security Configuration Assessment)은 설정을 CIS 벤치마크와 비교한다. 이 실습망은 인터넷이 없어서 취약점 탐지를 쓰지 않는다. SCA 결과와 PC의 기록으로 무엇을 먼저 고칠지 정한다. 그리고 한 항목을 실제로 고쳐 기록과 재점검으로 확인한 뒤 되돌린다.'),
 h('학습 목표'),ul('Windows의 OS 빌드, 업데이트 목록, Defender 서명 날짜를 확인한다.','Core에서 취약점 탐지가 꺼진 이유를 설정 파일로 확인한다.','SCA 결과에서 앞 장의 탐지와 관련된 실패 항목을 고른다.','설정을 하나 고치고 새 기록(4688)과 SCA 재점검(19010)으로 확인한다.','항목마다 영향과 비용을 따져 우선순위를 정한다.'),
 fig('roadmap','도식 8-1. 8장 학습 순서.'),
 h('준비와 완료 기준'),
 table(['항목','내용'],[
 ['실행 위치','Windows 실습 PC의 관리자 PowerShell과 이벤트 뷰어, siem 컨테이너 셸, 독자 PC의 Wazuh 대시보드와 Discover'],
 ['선행 조건','7장을 마쳤다. Core가 '+RELEASE+' 이상이다.'],
 ['소요 시간','약 40분'],
 ['완료 기준','8.7의 점검표를 모두 확인한다.'],
 ['결과가 다를 때','각 절의 "결과가 다를 때"와 부록 B를 따른다.']],[29,98]),
 box('field','이 장은 Windows의 감사 정책과 레지스트리 값 하나를 바꾼다. 8.6에서 원래대로 되돌린다. 업무용 PC에서는 변경 관리 절차 없이 바꾸지 않는다. Defender는 켠 채로 둔다.'),
 brk=True,level='chapter')

b.section('8.1  기준값',
 p('1장 1.6과 같이 관리자 PowerShell을 연다. 먼저 OS와 업데이트 상태를 적는다. 취약점은 대부분 이 두 값으로 정해진다.'),
 c("Get-ComputerInfo -Property OsName,OSDisplayVersion,OsBuildNumber,OsInstallDate,OsLastBootUpTime | Format-List\nGet-HotFix | Sort-Object InstalledOn | Format-Table HotFixID,Description,InstalledOn -AutoSize",'OS 버전과 설치된 업데이트를 확인한다.','Get-ComputerInfo는 OS 정보를 출력한다. Get-HotFix는 설치된 업데이트(KB)의 목록이다. Description의 Security Update는 보안 업데이트이다.','아래와 같다. 날짜는 PC마다 다르다.',where=WPS),
 code('OsName           : Microsoft Windows 11 Enterprise Evaluation\nOSDisplayVersion : 26H2\nOsBuildNumber    : 26300\nOsInstallDate    : 12/5/2026 10:35:51 PM\nOsLastBootUpTime : 12/6/2026 9:26:58 PM\n\nHotFixID  Description     InstalledOn\n--------  -----------     -----------\nKB5129195 Security Update 9/13/2026 12:00:00 AM\nKB5124007 Security Update 9/13/2026 12:00:00 AM\nKB5126052 Update          9/13/2026 12:00:00 AM\nKB5121794 Update          9/13/2026 12:00:00 AM'),
 p('업데이트 네 건이 모두 9월 13일이다. 이 PC는 설치 이미지에 들어 있던 업데이트만 있고 그 뒤로는 받지 않았다. 인터넷이 없는 실습망이기 때문이다. 업무용 PC라면 석 달 동안 보안 업데이트가 없는 것이 첫 번째 발견 사항이다.'),
 c("Get-MpComputerStatus | Format-List AMProductVersion,AntivirusSignatureVersion,AntivirusSignatureLastUpdated,AntivirusSignatureAge",'Defender의 엔진 버전과 서명 날짜를 확인한다.','서명(signature)은 Defender가 악성코드를 알아보는 데 쓰는 정의 파일이다. AntivirusSignatureAge는 서명이 몇 일 지났는지이다.','아래와 같다.',where=WPS),
 code('AMProductVersion              : 4.18.25080.5\nAntivirusSignatureVersion     : 1.437.1.0\nAntivirusSignatureLastUpdated : 9/17/2025 11:08:41 AM\nAntivirusSignatureAge         : 445'),
 p('서명이 445일 지났다. 7장의 EICAR처럼 오래된 시험 파일은 잡지만, 그 뒤에 나온 악성코드는 잡지 못할 수 있다. 실시간 보호가 켜져 있다는 것과 최신 위협을 잡는다는 것은 다른 이야기이다.'),
 h('Core의 취약점 탐지'),
 p('C01-02로 siem 컨테이너 셸에 들어가 Manager 설정을 본다.'),
 c("grep -n '<vulnerability-detection>' /var/ossec/etc/ossec.conf\nexit",'Manager의 취약점 탐지 설정을 확인한다.','vulnerability-detection은 에이전트가 보낸 프로그램 · 업데이트 목록을 CVE 정보와 비교하는 기능이다. CVE 정보는 인터넷에서 내려받는다.','아래 한 줄이 나온다.',where=SIEM),
 code('23:  <vulnerability-detection><enabled>no</enabled></vulnerability-detection>'),
 p('Core는 인터넷이 없는 실습망에 설치하므로 취약점 탐지를 끈 상태로 배포한다. 그래서 대시보드의 Vulnerability Detection 화면에는 결과가 없다. 이 장에서는 위의 업데이트 목록을 사람이 보고, 설정은 SCA로 본다.'),
 box('blind','취약점 탐지를 켜도 CVE 정보를 받을 수 없으면 결과가 비어 있다. 결과가 없다는 것이 취약점이 없다는 뜻은 아니다. 업무망에서는 CVE 정보를 받을 수 있는지부터 확인한다.'),
 h('결과가 다를 때'),
 p('Get-HotFix 목록이 더 길면 그 PC는 업데이트를 받은 것이다. 그대로 적는다. AntivirusSignatureAge는 날마다 1씩 늘어난다.'))

b.section('8.2  SCA 점검 결과',
 p('SCA는 에이전트가 정해진 점검표(정책 파일)를 읽어 PC의 설정을 검사하는 기능이다. 검사 결과는 Manager로 가서 대시보드에 나온다.'),
 c("Get-Content 'C:\\Program Files (x86)\\ossec-agent\\ossec.conf' | Select-String -Pattern '<sca>' -Context 0,5 |\n  Select-Object -First 1 | ForEach-Object { $_.Line; $_.Context.PostContext }\nGet-ChildItem 'C:\\Program Files (x86)\\ossec-agent\\ruleset\\sca' | Format-Table Name,Length",'에이전트의 SCA 설정과 정책 파일을 확인한다.','scan_on_start는 에이전트가 시작할 때 검사한다는 뜻이다. interval은 검사 간격이다. 정책 파일은 ruleset\\sca 폴더에 있다.','아래와 같다.',where=WPS),
 code('  <sca>\n    <enabled>yes</enabled>\n    <scan_on_start>yes</scan_on_start>\n    <interval>12h</interval>\n    <skip_nfs>yes</skip_nfs>\n  </sca>\n\nName                      Length\n----                      ------\ncis_win11_enterprise.yml 1160666'),
 p('정책은 CIS Microsoft Windows 11 Enterprise Benchmark v3.0.0 하나이다. 12시간마다, 그리고 에이전트가 시작할 때마다 검사한다.'),
 p('독자 PC의 Wazuh 대시보드에서 메뉴 → Configuration Assessment를 열고 에이전트 office-win01을 고른다.'),
 screen('sca-overview','office-win01의 SCA 결과.'),
 table(['값','책의 실행','뜻'],[
 ['Passed','124','권장값과 같다'],
 ['Failed','349','권장값과 다르다'],
 ['Not applicable','9','이 PC에 해당하지 않는다'],
 ['Score','26%','Passed ÷ (Passed + Failed)']],[30,25,72]),
 p('점검 항목은 482개이고 349개가 실패이다. 점수는 26%이다. CIS 벤치마크는 회사 PC를 단단하게 잠그는 기준이라 기본 설치 상태의 PC는 대부분 실패한다. 349개를 모두 고치는 것은 이 장의 목표가 아니다. 앞 장의 조사에 영향을 주는 항목을 먼저 고른다.'),
 box('blind','SCA는 설정을 본다. 업데이트가 빠졌는지, Defender 서명이 오래됐는지는 보지 않는다. 8.1의 445일 지난 서명은 SCA 점수에 나타나지 않는다. 점수가 높아도 8.1의 확인은 따로 한다.'),
 h('결과가 다를 때'),
 p('Configuration Assessment에 결과가 없으면 에이전트가 아직 검사를 마치지 않았다. 몇 분 뒤 Refresh를 누른다. 숫자는 PC 상태에 따라 몇 개 다를 수 있다.'))

b.section('8.3  실패 항목과 앞 장의 기록',
 p('Checks 검색창에 낱말을 넣어 항목을 찾는다. 먼저 5장과 6장에서 쓴 프로세스 실행 기록과 관련된 항목이다.'),
 screen('sca-pc-failed','Process Creation 검색 · 두 항목 실패.'),
 p('26144는 프로세스 생성 감사(Audit Process Creation), 26222는 그 기록에 명령줄을 넣는 설정이다. 둘 다 실패이다. Windows에서 확인한다.'),
 c("auditpol /get /subcategory:\"Process Creation\"\n(Get-ItemProperty "+AUD+").ProcessCreationIncludeCmdLine_Enabled\nGet-WinEvent -FilterHashtable @{ LogName='Security'; Id=4688 } -ErrorAction SilentlyContinue | Measure-Object | Format-List Count",'프로세스 생성 감사 설정, 명령줄 설정, Security 4688의 수를 본다.','auditpol은 감사 정책 명령이다. 4688은 Security 로그의 프로세스 생성 기록이다. 명령줄 설정 값이 없으면 빈 줄이 나온다.','No Auditing, 빈 줄, Count 0이 나온다.',where=WPS),
 code('System audit policy\nCategory/Subcategory                      Setting\nDetailed Tracking\n  Process Creation                        No Auditing\n\nCount : 0'),
 p('이 PC의 Security 로그에는 프로세스 생성 기록이 없다. 5장과 6장에서 프로세스를 찾을 수 있었던 것은 Sysmon 1 덕분이다. Sysmon이 멈추거나 지워지면 프로세스 실행 기록이 하나도 남지 않는다.'),
 p('다음은 6장의 자격 증명과 관련된 LSASS 항목이다. 검색창에 LSASS를 넣는다.'),
 screen('sca-lsass','LSASS 검색.'),
 c("Get-ItemProperty 'HKLM:\\SYSTEM\\CurrentControlSet\\Control\\Lsa' | Format-List RunAsPPL",'LSASS 보호 설정을 확인한다.','RunAsPPL은 LSASS를 보호 프로세스로 실행하는 설정이다. 1은 UEFI 잠금과 함께 켬, 2는 UEFI 잠금 없이 켬이다.','RunAsPPL : 2가 나온다.',where=WPS),
 p('26270은 실패이지만 LSASS 보호는 이미 켜져 있다. CIS는 UEFI 잠금(값 1)까지 요구하고 이 PC는 2이다. 실패라는 글자만 보면 보호가 없는 것처럼 보인다. 실제 값을 확인하고 판단한다. 26177(WDigest)은 통과이다. 메모리에 평문 비밀번호를 남기지 않는 설정이다.'),
 p('마지막으로 7장의 로그 크기와 관련된 항목이다. 검색창에 maximum log file size를 넣는다.'),
 screen('sca-logsize','로그 최대 크기 항목.'),
 c("(Get-WinEvent -ListLog Security).MaximumSizeInBytes / 1KB\nTest-Path 'HKLM:\\SOFTWARE\\Policies\\Microsoft\\Windows\\EventLog\\Security'",'Security 로그의 최대 크기(KB)와 정책 키가 있는지 본다.','26376은 정책 레지스트리의 MaxSize 값을 본다. 정책 키가 없으면 실패이다.','20480과 False가 나온다.',where=WPS),
 p('Security 로그는 20480KB(20MB)이고 CIS 권장값은 196608KB 이상이다. 7장에서 20MB의 Security 로그에는 3776건이 있었다. 8.4에서 프로세스 생성 감사를 켜면 기록이 크게 늘어 오래된 기록이 더 빨리 덮어쓰인다.'),
 table(['SCA','항목','결과','관련 장'],[
 ['26144','Audit Process Creation','failed','5 · 6장 프로세스'],
 ['26222','Include command line','failed','5 · 6장 프로세스'],
 ['26460','Script Block Logging','passed','5장 4104'],
 ['26270','LSASS 보호(UEFI 잠금)','failed','6장 자격 증명'],
 ['26177','WDigest 인증','passed','6장 자격 증명'],
 ['26376','Security 로그 크기','failed','7장 로그 보존'],
 ['26395','실시간 보호 끄기 금지','passed','7장 Defender']],[17,46,20,44]),
 h('결과가 다를 때'),
 p('검색 결과가 비면 검색창의 낱말을 영어로 다시 넣는다. 항목 제목은 영어이다.'))

b.section('8.4  고치고 다시 점검',
 box('predict','프로세스 생성 감사를 켜면 Security 로그에 무엇이 새로 남을까? SCA 결과는 언제 바뀔까? Wazuh 경보는 몇 건 늘어날까?'),
 p('26144와 26222를 고친다. 바꾸기 전에 시각을 변수에 적어 둔다.'),
 c("$t8 = Get-Date\n$k = "+AUD+"\nauditpol /set /subcategory:\"Process Creation\" /success:enable\nNew-ItemProperty -Path $k -Name ProcessCreationIncludeCmdLine_Enabled -Value 1 -PropertyType DWord -Force |\n  Format-List ProcessCreationIncludeCmdLine_Enabled\nauditpol /get /subcategory:\"Process Creation\"",'프로세스 생성 감사를 켜고 명령줄 값을 1로 만든다.','/success:enable은 성공한 프로세스 생성을 기록한다. New-ItemProperty -Force는 값이 없으면 만들고 있으면 바꾼다. DWord는 32비트 숫자 값이다.','값 1과 Process Creation Success가 나온다.',where=WPS),
 code('The command was successfully executed.\n\nProcessCreationIncludeCmdLine_Enabled : 1\n\nSystem audit policy\nCategory/Subcategory                      Setting\nDetailed Tracking\n  Process Creation                        Success'),
 c("Get-WinEvent -FilterHashtable @{ LogName='Security'; Id=4719; StartTime=$t8 } | Format-List TimeCreated,RecordId",'감사 정책을 바꾼 기록을 본다.','4719는 시스템 감사 정책이 바뀌었을 때 Security 로그에 남는다.','한 건이 나온다. 책의 실행에서는 04:11:42, 기록 3809였다.',where=WPS),
 screen('ev-4719','Security 4719 · 감사 정책 변경(Success Added).'),
 p('4719에는 바꾼 계정(Docker), 하위 범주(Process Creation), 변경 내용(Success Added)이 있다. 침입자가 감사를 끄면 같은 4719에 Success removed가 남는다. Wazuh에서는 60112(Windows Audit Policy changed, 수준 8)이다.'),
 c("whoami /user\nStart-Sleep -Seconds 2\nGet-WinEvent -FilterHashtable @{ LogName='Security'; Id=4688; StartTime=$t8 } | Where-Object Message -like '*whoami*' |\n  "+EVD+"    '{0} {1} {2} {3}' -f $_.RecordId,$d.NewProcessId,$d.ParentProcessName,$d.CommandLine\n  }",'명령 하나를 실행하고 그 4688을 찾는다.','NewProcessId는 새 프로세스의 번호(16진수), ParentProcessName은 부모, CommandLine은 명령줄이다.','whoami 결과 뒤에 4688 한 줄이 나온다.',where=WPS),
 code('3811 0x2178 C:\\Windows\\System32\\WindowsPowerShell\\v1.0\\powershell.exe "C:\\WINDOWS\\system32\\whoami.exe" /user'),
 screen('ev-4688','Security 4688 3811 · 이벤트 속성의 Process Information.',90),
 p('Security 로그에 프로세스 생성 기록이 생겼다. Creator Process ID 0x21f0은 10진수로 8688, 이 창이다. 명령줄도 들어 있다. 이제 Sysmon이 없어도 Security 로그로 프로세스를 따라갈 수 있다.'),
 h('SCA 재점검'),
 p('SCA는 12시간마다 검사한다. 에이전트를 다시 시작하면 바로 검사한다(scan_on_start).'),
 c("Restart-Service WazuhSvc\nGet-Service WazuhSvc | Format-Table Name,Status",'에이전트를 다시 시작해 SCA 검사를 바로 실행한다.','WazuhSvc는 Wazuh 에이전트 서비스이다. 다시 시작하면 Manager와 다시 연결하고 SCA 검사를 시작한다.','Running이 나온다. 약 1분 뒤 검사가 끝난다.',where=WPS),
 p('1분 뒤 대시보드의 Configuration Assessment에서 Refresh를 누르고 Process Creation을 검색한다.'),
 screen('sca-after-pc','재점검 뒤 · 두 항목 통과(126 · 347).'),
 p('두 항목이 Passed로 바뀌었다. Passed 126, Failed 347이다. 점수는 26%로 같다. 항목 두 개는 점수를 거의 움직이지 않는다. 점수가 아니라 고친 항목이 무엇을 기록하게 했는지가 중요하다.'),
 h('고친 뒤의 비용'),
 p('Discover에서 4688 경보(67027)를 찾는다. 시간 범위는 고친 시각부터 8분이다.'),
 c('agent.name:"office-win01" and rule.id:67027','프로세스 생성 경보의 양을 본다.','67027은 Security 4688에서 나는 규칙이다(수준 3).','책의 실행에서는 96건이 나왔다.',where=DISC,prefix='Q'),
 screen('discover-4688-volume','4688 경보 96건 · 대부분 SCA 검사 중.'),
 p('96건 중 79건이 04:12 한 분에 몰렸다. 부모가 wazuh-agent.exe인 auditpol.exe가 27건이다. SCA 검사가 점검 명령을 실행할 때마다 4688이 남은 것이다. 감사를 켜면 Security 로그가 빨리 찬다. 8.3의 로그 크기 항목(26376)을 함께 봐야 하는 이유이다.'),
 c('agent.name:"office-win01" and rule.id:(92205 or 92066 or 92021 or 92031)','SCA 검사 중에 난 PowerShell 경보를 본다.','시간 범위는 검사가 돈 1분이다. 이 규칙들은 Sysmon 기록에서 난다.','책의 실행에서는 30건이 나왔다.',where=DISC,prefix='Q'),
 screen('discover-sca-noise','SCA 검사가 만든 경보 30건(04:17).'),
 p('SCA는 secedit, net user, auditpol 같은 명령을 SYSTEM 권한으로 실행한다. 그래서 92205(수준 9), 92066, 92021, 92031이 났다. 부모는 C:\\Program Files (x86)\\ossec-agent\\wazuh-agent.exe이다.'),
 box('blind','수준 9 경보라도 부모가 wazuh-agent.exe이고 시각이 SCA 검사 시각(19005 경보)과 같으면 점검 도구의 동작이다. 반대로 침입자가 같은 명령을 쓰면 부모가 다르다. 부모 프로세스와 시각으로 나눈다. 규칙을 끄지 않는다.'),
 fig('fix','도식 8-2. 고치고 확인하기.'),
 h('결과가 다를 때'),
 p('SCA 결과가 바뀌지 않으면 1분 더 기다리고 Refresh를 누른다. 4688이 없으면 auditpol /get에서 Success가 나오는지 다시 본다.'))

b.section('8.5  우선순위',
 p('고칠 항목은 영향과 비용으로 고른다. 영향은 고치면 무엇을 막거나 기록하게 되는지이다. 비용은 기록량, 업무 영향, 되돌리기 어려움이다.'),
 table(['항목','지금 상태','고치면','비용','순위'],[
 ['보안 업데이트','9월 13일 이후 없음','알려진 취약점 제거','재부팅 · 호환성 확인','1'],
 ['Defender 서명','445일 지남','최신 악성코드 탐지','없음(업데이트 경로 필요)','1'],
 ['26144 · 26222 프로세스 감사','No Auditing','Security 4688로 프로세스 추적','기록 증가','2'],
 ['26376 Security 로그 크기','20MB','기록 보존 기간 증가','디스크','2'],
 ['26461 PowerShell Transcription','꺼짐','명령 입출력 기록','파일 관리','3'],
 ['26270 LSASS 보호(UEFI 잠금)','켬(값 2)','되돌리기 어렵게 잠금','되돌리기 어려움','3']],[34,24,28,28,13]),
 p('업데이트와 서명은 SCA 점수에 없지만 가장 먼저이다. 다음은 앞 장의 조사에 필요한 기록을 남기는 설정이다. 프로세스 감사와 로그 크기는 함께 고친다. 하나만 고치면 기록이 늘어 오래된 기록이 더 빨리 사라진다. LSASS는 이미 보호가 켜져 있으므로 뒤로 미룬다.'),
 box('field','업무망에서는 SCA 실패 항목을 하나씩 바로 고치지 않는다. 그룹 정책(GPO)으로 한 번에 배포하고 변경 기록을 남긴다. 실습 PC에서 레지스트리를 직접 바꾼 것은 기록이 어떻게 바뀌는지 보기 위해서이다.'))

b.section('8.6  되돌리기',
 p('이 장에서 바꾼 두 값을 원래대로 돌린다. 감사 정책 키(Audit)는 처음부터 있었으므로 값만 지운다.'),
 c("auditpol /set /subcategory:\"Process Creation\" /success:disable\nRemove-ItemProperty -Path $k -Name ProcessCreationIncludeCmdLine_Enabled\nauditpol /get /subcategory:\"Process Creation\"\nRestart-Service WazuhSvc",'프로세스 생성 감사를 끄고 명령줄 값을 지운 뒤 에이전트를 다시 시작한다.','/success:disable은 성공 기록을 끈다. Remove-ItemProperty는 값 하나를 지운다.','No Auditing이 나온다.',where=WPS),
 p('1분 뒤 Configuration Assessment에서 Process Creation을 검색하면 두 항목이 Failed로 돌아간다. 결과는 Passed 124, Failed 349로 8.2와 같다. 이때 SCA 경보는 19011(passed에서 failed로, 수준 9)이다. Security에는 Success removed의 4719가 남는다. 감사를 켜 둔 6분 동안 남은 4688 97건은 지우지 않으므로 그대로 있다.'),
 p('SCA 경보는 결과가 바뀐 항목에서만 난다. 계속 실패인 349개는 검사할 때마다 경보를 내지 않는다. 검사마다 나는 것은 점수 요약 19005(30% 미만, 수준 9) 한 건이다.'),
 h('결과가 다를 때'),
 p('Remove-ItemProperty가 값이 없다는 오류를 내면 이미 지워진 것이다. auditpol /get이 Success이면 C08-12의 /success:disable을 다시 실행한다.'))

b.section('8.7  경보 한눈에',
 p('Discover의 시간 범위를 04:11~04:19(KST)로 잡고 이 장의 설정 변경 경보를 모은다.'),
 c('agent.name:"office-win01" and rule.id:(60112 or 19010 or 19011)','감사 정책 변경과 SCA 결과 변경 경보를 모두 본다.','60112는 4719, 19010은 failed에서 passed, 19011은 passed에서 failed이다.','여섯 건이 나온다.',where=DISC,prefix='Q'),
 screen('discover-sca-change','8장 실습의 설정 변경 경보 여섯 건.'),
 table(['시각(KST)','Wazuh','수준','내용'],[
 ['04:11:45','60112','8','4719 3809 · Success added'],
 ['04:12:19','19010','3','26144 failed → passed'],
 ['04:12:21','19010','3','26222 failed → passed'],
 ['04:17:17','60112','8','4719 3927 · Success removed'],
 ['04:17:45','19011','9','26144 passed → failed'],
 ['04:17:47','19011','9','26222 passed → failed']],[24,20,14,69]),
 p('고친 쪽(19010)은 수준 3이고 나빠진 쪽(19011)은 수준 9이다. 감사를 끈 기록(60112 Success removed)과 19011이 함께 나오면 누군가 기록을 줄인 것이다. 7장의 로그 삭제와 같은 의도로 볼 수 있다.'),
 table(['점검 항목','확인'],[
 ['OS 빌드, 업데이트 목록, Defender 서명 날짜를 사건 노트에 적었다',''],
 ['SCA Passed · Failed · Score를 적었다',''],
 ['4719 · 4688의 기록 번호를 적었다',''],
 ['auditpol Process Creation No Auditing',''],
 ['ProcessCreationIncludeCmdLine_Enabled 값 없음',''],
 ['SCA 26144 · 26222 Failed(124 · 349)','']],[90,37]))

b.section('8장 정리',
 h('핵심 정리'),ul(
 '취약점은 OS 빌드와 업데이트 목록으로 먼저 본다. 이 실습망은 인터넷이 없어 Wazuh 취약점 탐지를 끈 상태이다.',
 'SCA는 설정을 CIS 벤치마크와 비교한다. 업데이트와 Defender 서명 날짜는 보지 않는다.',
 '실패 항목 중 앞 장의 조사에 필요한 기록을 남기는 것부터 고른다. 실패라도 실제 값을 확인한다(RunAsPPL 2).',
 '고친 결과는 새 기록(4719 · 4688)과 SCA 재점검(19010)으로 확인한다.',
 '감사를 켜면 기록과 경보가 늘어난다. SCA 검사 자체도 경보를 만든다. 로그 크기를 함께 고친다.',
 'SCA 경보는 결과가 바뀐 항목에서만 난다. passed에서 failed로 바뀐 19011은 수준 9이다.'),
 h('확인 문제'),ol(
 'Vulnerability Detection 화면에 결과가 없다. 이 PC에 취약점이 없다고 보고해도 되는가?',
 'SCA 점수가 26%에서 27%로 올랐다. 무엇을 고쳤는지 어떻게 확인하는가?',
 '26270(LSASS 보호)이 실패이다. LSASS 보호가 꺼져 있다고 보고해도 되는가?',
 '프로세스 생성 감사를 켠 뒤 Security 로그가 이틀 만에 가득 찼다. 무엇을 함께 고쳐야 했는가?',
 '수준 9의 92205 경보가 12시간마다 한 번씩 몰려서 난다. 무엇부터 확인하는가?',
 '19011 경보와 60112(Success removed)가 같은 분에 났다. 무엇을 의심하는가?'),
 h('확인 문제 해설'),ol(
 '안 된다. 이 실습망은 취약점 탐지가 꺼져 있고 CVE 정보도 받을 수 없다. Get-HotFix로 업데이트 날짜를 보고 판단한다.',
 'Discover에서 19010을 찾는다. data.sca.check.id와 제목으로 바뀐 항목을 알 수 있다. Windows에서는 4719나 해당 레지스트리 값을 확인한다.',
 '안 된다. RunAsPPL이 2이면 보호는 켜져 있고 UEFI 잠금만 없다. CIS는 값 1을 요구한다.',
 'Security 로그 최대 크기(26376)이다. 기록이 늘어나는 만큼 크기를 늘리거나 Core로 보내는 기록을 확인한다.',
 '부모 프로세스가 wazuh-agent.exe인지, 같은 시각에 SCA 요약 19005가 났는지 본다. 그렇다면 SCA 검사의 동작이다.',
 '누군가 감사 정책을 끄고 기록을 줄였다. 4719의 계정과 ClientProcessId를 보고, Sysmon 1에서 auditpol 실행을 찾는다.'),
 h('더 읽을거리'),
 p('Wazuh SCA의 동작과 정책 파일 형식이다.'),
 link('Wazuh 문서 · Security Configuration Assessment','https://documentation.wazuh.com/current/user-manual/capabilities/sec-config-assessment/index.html'),
 p('Wazuh 취약점 탐지의 동작과 필요한 정보이다.'),
 link('Wazuh 문서 · Vulnerability detection','https://documentation.wazuh.com/current/user-manual/capabilities/vulnerability-detection/index.html'),
 p('4688과 명령줄 기록 설정이다.'),
 link('Microsoft Learn · Command line process auditing','https://learn.microsoft.com/windows-server/identity/ad-ds/manage/component-updates/command-line-process-auditing'),
 p('LSASS 보호(RunAsPPL)의 값과 UEFI 잠금이다.'),
 link('Microsoft Learn · Configuring additional LSA protection','https://learn.microsoft.com/windows-server/security/credentials-protection-and-management/configuring-additional-lsa-protection'),
 p('감사를 줄이는 동작에 해당하는 MITRE ATT&CK 기법이다.'),
 link('MITRE ATT&CK · T1562.002 Disable Windows Event Logging','https://attack.mitre.org/techniques/T1562/002/'))

b.section('8장 참고 자료',
 h('[1] xOC Range Core 릴리스'),
 p('이 장의 실측에 쓴 Core 릴리스이다. 8장을 위해 Core를 바꾸지 않았다.'),
 link('xOC Range Core 릴리스 · '+RELEASE,'https://github.com/mrgrit/hack_ir_release/releases'),
 h('[2] Wazuh 규칙'),
 p('19005 · 19010 · 19011은 SCA 규칙(0570-sca_rules.xml), 60112는 Windows 보안 로그 규칙, 67027은 4688 규칙이다. siem 컨테이너의 /var/ossec/ruleset/rules/에서 규칙 ID로 찾는다.'))

if __name__=='__main__':
    b.save()
