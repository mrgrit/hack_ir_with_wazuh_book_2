"""REV02 chapter 6 (book 2): credential access and outbound communication. Every output quoted here was measured on the
xoc-core VM (192.168.0.37, release xocrange-core-20261206-983c959, 2026-12-07 01:08 KST). Measurements and incidents
are in editorial/rev02/chapter06-measure.md, the plan in chapter06-plan.md."""
from rev02_common import *
b=Chapter(6,'자격증명 접근과 외부 통신');c=b.command
fig=lambda name,cap:image(f'assets/figures/rev02/chapter06/{name}.png',cap)
from chapter06_screens import screen, ref
RELEASE='xocrange-core-20261206-983c959'
WPS='Windows 실습 PC · 관리자 PowerShell';DISC='독자 PC · Discover';SIEM='siem 컨테이너 · 셸'
SYS="Get-WinEvent -FilterHashtable @{ LogName='Microsoft-Windows-Sysmon/Operational';"
EVD="ForEach-Object {\n    $d = @{}\n    ([xml]$_.ToXml()).Event.EventData.Data | ForEach-Object { $d[$_.Name] = $_.'#text' }\n"
URL='http://10.20.32.80:8080/?book=book2-ch06'

b.section('6장  자격증명 접근과 외부 통신',
 p('침입자는 PC에 들어온 뒤 두 가지를 노린다. 하나는 다른 PC에도 쓸 수 있는 자격증명이다. Windows에서 로그온한 사용자의 인증 자료는 lsass.exe(Local Security Authority Subsystem Service) 프로세스의 메모리에 있다. 다른 하나는 밖으로 나가는 통신이다. 명령을 받고 결과를 보내는 연결은 짧은 간격으로 반복된다.'),
 p('이 장에서는 lsass.exe에 접근하는 동작, 같은 웹 주소로 세 번 요청하는 동작, 이름을 묻는 DNS 질의를 실습용으로 재현한다. 그리고 Sysmon 10 · 3 · 22가 각각 무엇을 남기는지, Wazuh 경보가 되는 것과 되지 않는 것을 구분한다.'),
 h('학습 목표'),ul('lsass.exe의 보호 상태를 설정값과 시작 기록으로 확인한다.','Sysmon 10의 GrantedAccess를 읽고, 보호된 lsass.exe에서 거부된 접근은 기록이 없다는 것을 설명한다.','반복 HTTP 요청을 Windows의 Sysmon 3과 web 서버의 ModSecurity 기록에서 출발 포트로 잇는다.','Sysmon 22의 QueryStatus로 성공과 실패를 읽고, 같은 프로세스의 반복 질의는 남지 않는다는 한계를 설명한다.'),
 fig('roadmap','도식 6-1. 6장 학습 순서.'),
 h('준비와 완료 기준'),
 table(['항목','내용'],[
 ['실행 위치','Windows 실습 PC의 관리자 PowerShell과 이벤트 뷰어, siem 컨테이너 셸, 독자 PC의 Discover'],
 ['선행 조건','5장을 마쳤다. Core가 '+RELEASE+' 이상이다.'],
 ['소요 시간','약 40분'],
 ['완료 기준','6.7의 점검표를 모두 확인한다.'],
 ['결과가 다를 때','각 절의 "결과가 다를 때"와 부록 B를 따른다.']],[29,98]),
 box('field','이 장은 파일을 만들거나 설정을 바꾸지 않는다. lsass.exe의 메모리는 읽지 않는다. 시작 시각만 읽는다. 웹 요청은 실습망의 web 서버로만 보낸다. Defender는 켠 채로 진행한다.'),
 brk=True,level='chapter')

b.section('6.1  실습 전 기준값',
 p('1장 1.6과 같이 Windows 화면에서 관리자 PowerShell을 연다. 이 장의 명령은 모두 이 창 하나에서 실행한다. 6.3부터 이 창의 프로세스 번호($PID)와 시작 시각($start)을 쓴다.'),
 c('hostname\n$PID\nGet-Service WazuhSvc,Sysmon64 | Format-Table Name,Status,StartType','컴퓨터 이름, 이 PowerShell의 프로세스 번호, 두 센서의 상태를 확인한다.','$PID는 지금 PowerShell 자신의 프로세스 번호를 담은 자동 변수이다.','OFFICE-WIN01과 숫자 하나가 나오고 두 서비스가 Running, Automatic이다. 책의 실행에서 $PID는 8688이었다.',where=WPS),
 p('$PID 값을 사건 노트에 적는다. 이 장의 Sysmon 기록에서 이 창이 만든 기록을 고를 때 쓴다.'),
 c("$x = [xml](Get-Content C:\\OEM\\sysmon.xml -Raw)\n$x.Sysmon.EventFiltering.RuleGroup.ChildNodes |\n  Where-Object Name -in 'ProcessAccess','NetworkConnect','DnsQuery' |\n  ForEach-Object { '{0} {1} {2}' -f $_.Name,$_.onmatch,$_.ChildNodes.Count }",'Sysmon 설정 파일에서 이 장에 쓰는 세 이벤트의 필터를 확인한다.','[xml]은 파일 내용을 XML 객체로 바꾼다. onmatch는 include(조건에 맞는 것만 기록) 또는 exclude(조건에 맞는 것은 빼고 기록)이다. ChildNodes.Count는 조건의 개수이다.','아래 세 줄이 나온다.',where=WPS),
 code('NetworkConnect include 14\nProcessAccess include 1\nDnsQuery exclude 6'),
 table(['Sysmon 이벤트','필터','이 PC에서 남는 것'],[
 ['10 ProcessAccess','include 1개','다른 프로세스가 lsass.exe를 연 것만'],
 ['3 NetworkConnect','include 14개','powershell · cmd · certutil · curl 등 11개 프로그램과 C:\\Users\\ · C:\\ProgramData\\ · C:\\Windows\\Temp\\ 아래 프로그램의 연결'],
 ['22 DnsQuery','exclude 6개','.microsoft.com · .windowsupdate.com 등 다섯 도메인과 wpad를 뺀 모든 질의']],[34,26,67]),
 p('Sysmon은 모든 동작을 남기지 않는다. 설정 파일이 정한 것만 남긴다. 기록이 없을 때는 먼저 필터에서 빠졌는지 본다.'),
 c("Get-DnsClientServerAddress -AddressFamily IPv4 -InterfaceAlias Ethernet |\n  Format-Table InterfaceAlias,ServerAddresses\n$start = Get-Date",'이 PC가 쓰는 DNS 서버를 확인하고 실습 시작 시각을 변수에 넣는다.','Get-DnsClientServerAddress는 네트워크 연결별 DNS 서버를 출력한다. $start는 이후 Get-WinEvent에서 이 시각 뒤의 기록만 고르는 데 쓴다.','Ethernet {172.30.70.1}이 나온다.',where=WPS),
 p('실습망에는 인터넷이 없다. DNS 서버 172.30.70.1은 실습망 안의 이름(office-pc 등)만 답한다. web 서버(10.20.32.80)는 Windows 실습 PC에서 8080 포트로만 닿는다.'))

b.section('6.2  LSASS 보호 상태',
 p('lsass.exe는 로그온을 처리하고 인증 자료를 메모리에 둔다. 침입자가 관리자 권한을 얻으면 이 메모리를 파일로 저장(덤프)해 해시나 암호를 꺼내려 한다. Windows는 이를 막으려고 lsass.exe를 보호된 프로세스(PPL, Protected Process Light)로 실행할 수 있다. PPL로 실행된 프로세스의 메모리는 관리자도 읽을 수 없다.'),
 c("Get-ItemProperty 'HKLM:\\SYSTEM\\CurrentControlSet\\Control\\Lsa' |\n  Format-List RunAsPPL,RunAsPPLBoot",'LSA 보호 설정값을 읽는다.','RunAsPPL은 lsass.exe를 보호된 프로세스로 실행할지 정하는 값이다.','RunAsPPL 2, RunAsPPLBoot 2이다.',where=WPS),
 table(['RunAsPPL','뜻'],[
 ['0 또는 없음','보호하지 않는다'],
 ['1','보호한다. UEFI 변수에 잠가 레지스트리로 끌 수 없다'],
 ['2','보호한다. UEFI 잠금 없음(Windows 11 22H2부터)']],[30,97]),
 p('설정값은 다음 부팅에 적용된다. 지금 실행 중인 lsass.exe가 실제로 보호되었는지는 시작 기록으로 확인한다.'),
 c("Get-WinEvent -FilterHashtable @{ LogName='System'; ProviderName='Microsoft-Windows-Wininit'; Id=12 } -MaxEvents 1 |\n  Format-List TimeCreated,Id,Message",'lsass.exe가 보호된 프로세스로 시작했다는 기록을 찾는다.','Wininit은 부팅 때 lsass.exe를 시작하는 프로세스이다. 이벤트 12가 보호 수준을 남긴다. -MaxEvents 1은 가장 최근 한 건이다. 첫 줄은 한 줄로 입력한다.','아래와 같다.',where=WPS),
 code('TimeCreated : 12/6/2026 9:27:05 PM\nId          : 12\nMessage     : LSASS.exe was started as a protected process with level: 4.'),
 screen('ev-wininit12','System · Wininit 12. LSASS 보호 시작 기록.'),
 p('시각은 이 PC가 마지막으로 부팅한 때이다. 이 기록이 마지막 부팅 시각에 없으면 설정값이 있어도 보호되지 않은 것이다. 이 PC에서 Credential Guard(가상화 기반 보호)는 꺼져 있다. 이 장에서 lsass.exe를 지키는 것은 PPL 하나이다.'),
 h('결과가 다를 때'),
 p('RunAsPPL이 없고 Wininit 12도 없으면 lsass.exe가 보호되지 않은 PC이다. 6.3의 Path와 Handle에 값이 나올 수 있다. 이 장의 명령은 메모리를 읽지 않으므로 그대로 진행하고 결과를 사건 노트에 적는다.'))

b.section('6.3  LSASS 접근 기록',
 p('Sysmon 10은 한 프로세스가 다른 프로세스를 열 때 남는다. 이 PC는 대상이 lsass.exe인 경우만 남긴다. 먼저 평소에 어떤 프로그램이 lsass.exe를 여는지 본다.'),
 c(SYS+" Id=10 } -MaxEvents 200 |\n  "+EVD+"    '{0} {1}' -f (Split-Path $d.SourceImage -Leaf),$d.GrantedAccess\n  } | Group-Object | Sort-Object Count -Descending | Format-Table Count,Name -AutoSize",'최근 Sysmon 10 200건을 연 프로그램과 권한별로 센다.','([xml]$_.ToXml()).Event.EventData.Data는 이벤트의 필드 목록이다. $d에 필드 이름과 값을 넣는다. Split-Path -Leaf는 경로에서 파일 이름만 남긴다. Group-Object는 같은 줄을 묶어 센다.','책의 실행 결과는 아래와 같다. 숫자는 PC마다 다르다.',where=WPS),
 code('Count Name\n----- ----\n  167 svchost.exe 0x1000\n   17 svchost.exe 0x2000\n    8 MsMpEng.exe 0x1000\n    6 MicrosoftEdgeUpdate.exe 0x1000\n    2 MsMpEng.exe 0x101000'),
 p('GrantedAccess는 연 프로세스가 받은 권한을 비트로 합친 값이다. 0x1000은 PROCESS_QUERY_LIMITED_INFORMATION(이름, 시작 시각 같은 제한된 정보 조회)이다. 서비스 호스트(svchost.exe)와 Defender(MsMpEng.exe)가 평소에 lsass.exe를 이 권한으로 연다. lsass.exe에 접근했다는 사실만으로는 침입이 아니다.'),
 h('PowerShell로 lsass.exe 열기'),
 box('predict','관리자 PowerShell이 lsass.exe의 시작 시각, 경로, 핸들을 읽으려 한다. 보호된 lsass.exe에서 어느 것이 성공할까? Sysmon 10은 몇 건 남을까?'),
 c('$l = Get-Process lsass\n$l | Format-List Id,ProcessName,StartTime\n"Path=[$($l.Path)] Handle=[$($l.Handle)]"','lsass.exe의 프로세스 정보를 읽는다.','Get-Process는 프로세스 객체를 돌려준다. StartTime은 제한된 정보 조회 권한으로 읽는다. Path는 메모리의 모듈 목록을, Handle은 모든 권한의 핸들을 요구한다. $( )는 문자열 안에서 식을 계산한다.','아래와 같다. Path와 Handle은 비어 있다.',where=WPS),
 code('Id          : 868\nProcessName : lsass\nStartTime   : 12/6/2026 9:27:05 PM\n\nPath=[] Handle=[]'),
 p('StartTime은 C06-05의 Wininit 12 시각과 같다. Path와 Handle은 보호된 lsass.exe가 거부했다. PowerShell은 속성을 읽다가 거부되면 오류 없이 빈 값을 돌려준다.'),
 c(SYS+" Id=10; StartTime=$start } |\n  Where-Object Message -like \"*SourceProcessId: $PID*\" |\n  Format-Table TimeCreated,RecordId -AutoSize",'이 창이 lsass.exe를 연 기록을 찾는다.','큰따옴표 안의 $PID는 이 창의 프로세스 번호로 바뀐다. Sysmon 10 메시지의 SourceProcessId 줄과 비교한다.','한 줄이 나온다. 책의 실행에서는 24189였다.',where=WPS),
 screen('ev-s10-lsass','Sysmon 10 · PowerShell이 lsass.exe를 연 기록.'),
 table(['항목','값','읽는 법'],[
 ['SourceImage · SourceProcessId','…\\powershell.exe · 8688','연 프로세스. 이 창이다'],
 ['SourceProcessGUID','{1b387ab5-5622-6b15-2901-…}','이 창의 GUID. 6.4 · 6.5의 기록과 같다'],
 ['TargetImage · TargetProcessId','…\\lsass.exe · 868','열린 프로세스'],
 ['GrantedAccess','0x1000','제한된 정보 조회만 받았다'],
 ['CallTrace','ntdll · KERNELBASE · System.ni.dll …','.NET(System.ni.dll)을 거쳐 열었다'],
 ['SourceUser · TargetUser','OFFICE-WIN01\\Docker · SYSTEM','연 계정과 lsass.exe의 계정']],[42,42,43]),
 p('기록은 성공한 StartTime 한 건뿐이다. 거부된 Path와 Handle은 남지 않았다. 책의 측정에서 Windows API로 직접 권한을 지정해 열어 보았다. 결과는 도식 6-2와 같다.'),
 fig('access','도식 6-2. 보호된 lsass.exe를 권한별로 열었을 때(책의 측정).'),
 p('0x1410은 0x1000에 PROCESS_QUERY_INFORMATION(0x400)과 PROCESS_VM_READ(0x10, 메모리 읽기)를 더한 값이다. 덤프 도구는 메모리 읽기 권한이 필요하다. 이 PC에서는 PPL이 이를 거부했고, 거부된 열기는 Sysmon 10을 남기지 않았다.'),
 box('blind','Sysmon 10은 열기에 성공한 접근만 남긴다. 보호된 lsass.exe를 덤프하려다 막힌 시도는 이 기록에 나타나지 않는다. 보호되지 않은 PC에서는 0x1010, 0x1410, 0x1fffff 같은 넓은 권한이 남는다.'),
 h('Discover에서 확인'),
 c('agent.name:"office-win01" and rule.id:"91815"','Get-Process를 실행한 블록의 경보를 찾는다.','규칙 ID 하나로 고른다.','C06-07 시각에 한 건이 나온다.',where=DISC,prefix='Q'),
 screen('discover-91815','91815 경보 한 건.'),
 screen('discover-91815-fields','91815 · 4104 1839의 필드.',110),
 p('91815(Powershell executing process discovery, 수준 4)는 4104의 ScriptBlockText에서 Get-Process를 찾는 규칙이다. Sysmon 10에서 난 경보가 아니다. processID 8688이 이 창이다.'),
 c('agent.name:"office-win01" and data.win.system.eventID:("3" or "10" or "22")','이 장에서 쓰는 Sysmon 3 · 10 · 22의 경보를 찾는다.','괄호 안의 or로 이벤트 ID 세 개를 고른다. 시간 범위는 실습한 15분이다.','No Results가 나온다.',where=DISC,prefix='Q'),
 screen('discover-sysmon-none','Sysmon 3 · 10 · 22 경보 없음.'),
 p('Wazuh에는 lsass.exe 접근 규칙 92900(수준 12)이 있다. GrantedAccess가 0x1010이나 0x40이고 연 프로그램이 C:\\Program Files 아래가 아닐 때 난다. 이번 0x1000은 해당하지 않는다. C01-02로 siem 컨테이너 셸에 들어가 archives에서 찾는다. 기록 번호는 C06-08에서 본 값으로 바꾼다.'),
 c("grep -rh '\"eventRecordID\":\"24189\"' /var/ossec/logs/archives/ \\\n  | grep office-win01 | head -n 1 | python3 -m json.tool \\\n  | grep -E '\"(eventID|grantedAccess|sourceImage|targetImage)\"'\nexit",'Manager가 받은 Sysmon 10 24189를 archives에서 찾는다.','5장 C05-14와 같은 형식이다. 마지막 grep -E는 필요한 네 줄만 남긴다.','아래 네 줄이 나온다. 이 기록에는 rule 항목이 없다.',where=SIEM),
 code('                "eventID": "10",\n                "sourceImage": "C:\\\\\\\\WINDOWS\\\\\\\\System32\\\\\\\\WindowsPowerShell\\\\\\\\v1.0\\\\\\\\powershell.exe",\n                "targetImage": "C:\\\\\\\\WINDOWS\\\\\\\\system32\\\\\\\\lsass.exe",\n                "grantedAccess": "0x1000",'),
 p('경로의 \\\\\\\\는 원래 경로의 역슬래시 하나이다. 에이전트와 json.tool이 각각 한 번씩 이스케이프했다. 에이전트는 Sysmon 10을 모두 보냈고 Manager는 경보 없이 archives에 남겼다.'),
 h('결과가 다를 때'),
 p('C06-08에 아무것도 나오지 않으면 C06-03의 $start를 이 창에서 넣었는지 확인한다. Path와 Handle에 값이 나오면 lsass.exe가 보호되지 않은 것이다. 6.2를 다시 확인한다.'))

b.section('6.4  반복되는 웹 요청',
 p('침입자의 프로그램은 일정한 간격으로 서버에 접속해 명령을 받는다. 이것을 비컨(beacon)이라고 한다. 이 실습은 같은 주소로 2초 간격의 요청을 세 번 보낸다. 실제 비컨은 간격이 몇 분에서 몇 시간이고 간격을 조금씩 흔든다.'),
 c("$url = '"+URL+"'\n1..3 | ForEach-Object {\n  $sent = (Get-Date).ToUniversalTime().ToString('HH:mm:ss.fff')\n  $r = Invoke-WebRequest -Uri $url -UseBasicParsing -DisableKeepAlive -TimeoutSec 10\n  [pscustomobject]@{ SentUtc=$sent; Status=$r.StatusCode; Bytes=$r.RawContentLength }\n  Start-Sleep -Seconds 2\n} | Format-Table -AutoSize",'web 서버로 2초 간격의 요청을 세 번 보낸다.','1..3은 1부터 3까지의 수이다. -DisableKeepAlive는 요청마다 새 연결을 만든다. SentUtc는 보낸 시각(UTC)이다.','아래와 같다. 시각은 실행할 때마다 다르다.',where=WPS),
 code('SentUtc      Status Bytes\n-------      ------ -----\n16:08:28.469    200   331\n16:08:30.532    200   331\n16:08:32.532    200   331'),
 c(SYS+" Id=3; StartTime=$start } |\n  Where-Object Message -like '*DestinationPort: 8080*' | Sort-Object RecordId |\n  "+EVD+"    '{0} {1} {2}:{3} {4}' -f $_.RecordId,$d.UtcTime,$d.SourceIp,$d.SourcePort,$d.ProcessGuid\n  }",'8080 포트로 나간 연결 기록을 시각, 출발 주소와 포트, GUID로 본다.','C06-06과 같은 방법으로 필드를 꺼낸다. Sort-Object RecordId는 기록 번호 순으로 놓는다.','세 줄이 나온다.',where=WPS),
 code('24190 2026-12-06 16:08:28.478 172.30.70.2:50650 {1b387ab5-5622-6b15-2901-000000000500}\n24191 2026-12-06 16:08:30.530 172.30.70.2:50651 {1b387ab5-5622-6b15-2901-000000000500}\n24192 2026-12-06 16:08:32.529 172.30.70.2:50652 {1b387ab5-5622-6b15-2901-000000000500}'),
 screen('ev-s3-8080','Sysmon 3 · 첫 번째 요청의 연결.'),
 p('세 연결의 ProcessGuid가 화면 6-2의 SourceProcessGUID와 같다. 같은 창이 만든 연결이다. 출발 포트는 연결마다 하나씩 늘었다. 간격은 약 2초로 일정하다.'),
 table(['판단 기준','이번 기록','비컨이면'],[
 ['간격','2.05초 · 2.00초','몇 분~몇 시간, 일정하거나 조금씩 흔듦'],
 ['목적지','10.20.32.80:8080 하나','같은 주소 · 같은 경로'],
 ['응답 크기','331바이트 세 번','명령이 없을 때 같은 크기'],
 ['프로세스','관리자 PowerShell','사용자가 열지 않은 프로그램']],[30,45,52]),
 p('세 번으로 비컨이라고 판정하지 않는다. 같은 프로세스, 같은 목적지, 일정한 간격, 같은 응답 크기를 오래 관찰하고, 그 프로그램을 누가 실행했는지 Sysmon 1로 확인한다.'),
 h('web 서버 쪽 기록'),
 p('web 서버 앞의 ModSecurity(웹 방화벽)는 주소가 숫자 IP인 Host 헤더를 경고한다(규칙 920350). Manager가 이 경고를 119671(수준 5) 경보로 만든다. 5장의 IEX 요청에서도 났다.'),
 c('rule.id:"119671" and data.transaction.remote_address:"10.20.70.10"','Windows 실습 PC가 보낸 요청의 ModSecurity 경보를 찾는다.','remote_address는 web 서버가 본 요청 주소이다. 시간 범위는 실습한 1분이다.','세 건이 나온다. agent.name은 xoc-manager이다.',where=DISC,prefix='Q'),
 screen('discover-119671','ModSecurity 119671 경보 세 건.'),
 screen('discover-119671-fields','119671 · 첫 번째 요청의 필드.',110),
 p('remote_port 50650이 Sysmon 3 24190의 SourcePort와 같다. 나머지 두 건은 50651, 50652이다. 실습망을 지나며 주소는 172.30.70.2에서 10.20.70.10으로 바뀌었지만 포트는 그대로였다. data.transaction.time은 16:08:30.417로 Sysmon 3보다 2초 늦다. 두 PC의 시계가 다르기 때문이다. 시각보다 포트로 잇는 것이 정확하다.'),
 fig('port','도식 6-3. 같은 연결의 양쪽 주소와 포트.'),
 p('200 응답은 Apache 접근 로그 규칙의 경보가 되지 않는다. 5장의 404는 31101이 되었다. siem 컨테이너 셸에서 archives의 접근 로그를 찾는다.'),
 c("grep -rhoa '10.20.70.10 - - [^{]*book2-ch06 HTTP/1.1.. 200 331' /var/ossec/logs/archives/ | sort -u\nexit",'archives에서 book2-ch06 요청의 접근 로그 줄을 찾는다.','-o는 맞는 부분만, -a는 파일을 글자로 읽는다. sort -u는 같은 줄을 하나만 남긴다.','세 줄이 나온다. 책의 실행에서는 앞선 측정의 세 줄(16:03)이 함께 나왔다.',where=SIEM),
 code('10.20.70.10 - - [06/Dec/2026:16:08:30 +0000] \\"GET /?book=book2-ch06 HTTP/1.1\\" 200 331\n10.20.70.10 - - [06/Dec/2026:16:08:32 +0000] \\"GET /?book=book2-ch06 HTTP/1.1\\" 200 331\n10.20.70.10 - - [06/Dec/2026:16:08:34 +0000] \\"GET /?book=book2-ch06 HTTP/1.1\\" 200 331'),
 p('User-Agent는 Mozilla/5.0 (Windows NT; Windows NT 10.0; en-US) WindowsPowerShell/5.1.26100.9444였다. Invoke-WebRequest가 붙이는 값이다. 5장의 Net.WebClient는 User-Agent가 없었다.'),
 h('결과가 다를 때'),
 p('Unable to connect to the remote server가 나오면 8080을 썼는지 확인하고 부록 B의 실습망 점검을 따른다. Sysmon 3이 없으면 C06-02에서 NetworkConnect 필터에 powershell.exe가 있는지 본다.'))

b.section('6.5  DNS 질의',
 p('통신하기 전에 프로그램은 이름을 주소로 바꾼다. 침입자의 서버 이름도 DNS 질의에 남는다. Sysmon 22는 프로세스가 물은 이름과 결과를 남긴다. 실습망에서 답이 있는 이름 하나와 답이 없는 이름 하나를 묻는다.'),
 c('Resolve-DnsName -Name office-pc -Type A -DnsOnly | Format-Table Name,Type,IPAddress\nResolve-DnsName -Name book2-ch06.invalid -Type A -DnsOnly -QuickTimeout','실습망의 PC 이름과 없는 이름을 묻는다.','Resolve-DnsName은 DNS 서버에 질의한다. -DnsOnly는 DNS만 쓰고 hosts 파일 등을 보지 않는다. .invalid는 실제로 쓰이지 않도록 예약된 최상위 도메인이다.','office-pc는 10.20.70.21이다. 두 번째는 빨간 오류 book2-ch06.invalid : DNS server failure가 나온다.',where=WPS),
 c(SYS+" Id=22; StartTime=$start } | Sort-Object RecordId |\n  "+EVD+"    '{0} {1} {2} {3} {4}' -f $_.RecordId,(Split-Path $d.Image -Leaf),$d.QueryName,$d.QueryStatus,$d.QueryResults\n  }",'이 장을 시작한 뒤의 DNS 질의 기록을 본다.','QueryStatus는 결과 코드이다. 0은 성공, 9002는 DNS 서버 실패이다. QueryResults는 받은 주소이다. 기록 번호 다음 칸은 질의한 프로그램이다.','powershell.exe의 두 이름이 한 줄씩 나온다. 다른 프로그램의 질의가 섞일 수 있다.',where=WPS),
 code('24011 powershell.exe book2-ch06.invalid 9002 -\n24038 powershell.exe office-pc 0 10.20.70.21;'),
 p('책의 실행에서는 같은 창이 앞선 측정에서 두 이름을 이미 물었다. 위 두 줄은 그때(UtcTime 16:03:54, 16:04:36. KST 01:03:54, 01:04:36)의 기록이다. 01:08에 다시 물었을 때는 Sysmon 22가 새로 남지 않았다. 아래 상자에서 이유를 설명한다.'),
 screen('ev-s22-office-pc','Sysmon 22 · 성공한 질의(office-pc).'),
 screen('ev-s22-invalid','Sysmon 22 · 실패한 질의(book2-ch06.invalid).'),
 table(['항목','24038','24011'],[
 ['QueryName','office-pc','book2-ch06.invalid'],
 ['QueryStatus','0(성공)','9002(DNS 서버 실패)'],
 ['QueryResults','10.20.70.21;','-'],
 ['Image · ProcessGuid','powershell.exe · {…-2901-…}','powershell.exe · {…-2901-…}']],[32,47,48]),
 p('실패한 질의도 기록된다. 침입자의 서버가 막혔거나 없어진 경우에도 이름은 남는다. 이 PC에서는 평소에도 OneDrive, Edge, 위젯이 g.live.com, ecs.office.com 같은 인터넷 이름을 물어 9002로 실패한다. 인터넷이 없는 실습망이기 때문이다. 실패 자체보다 어떤 프로세스가 어떤 이름을 물었는지를 본다.'),
 box('blind','책의 측정에서 같은 PowerShell이 같은 이름을 다시 물으면 DNS 캐시를 비워도 Sysmon 22가 다시 남지 않았다. 새 PowerShell이 물으면 다시 남았다. Sysmon 22는 질의 횟수를 세는 기록이 아니다. 반복 간격은 Sysmon 3이나 DNS 서버의 로그로 본다. 또 Get-DnsClientCache로 캐시를 조회하면 WmiPrvSE.exe가 캐시의 이름마다 Sysmon 22(QueryStatus 9701)를 남겼다. 조사 명령이 만든 기록과 구분한다.'),
 p('Sysmon 22에도 Wazuh 경보는 없다(Q06-02). siem 컨테이너 셸에서 archives를 찾는다.'),
 c("grep -rh '\"queryName\":\"office-pc\"' /var/ossec/logs/archives/ \\\n  | grep office-win01 | tail -n 1 | python3 -m json.tool \\\n  | grep -E '\"(eventID|eventRecordID|queryStatus|queryResults)\"'\nexit",'Manager가 받은 office-pc 질의 기록을 찾는다.','tail -n 1은 가장 최근 한 건이다.','eventID 22와 queryStatus 0, queryResults 10.20.70.21;이 나온다.',where=SIEM),
 h('결과가 다를 때'),
 p('office-pc가 실패하면 C06-03의 DNS 서버를 확인한다. C06-14에 기록이 없으면 그 이름을 이 창에서 이미 물었는지 확인한다. 새 PowerShell 창을 열어 다시 물으면 남는다.'))

b.section('6.6  기록 잇기와 경보 한눈에',
 p('Discover의 시간 범위를 실습한 1분으로 좁히고 이 장의 경보를 한 번에 찾는다. 책의 실행은 01:08~01:09(KST)였다.'),
 c('rule.id:("91815" or "119671")','이 장의 실습이 만든 경보를 모두 본다.','Windows 쪽과 web 서버 쪽 경보를 함께 고른다. agent.name은 넣지 않는다.','네 건이 나온다. 91815 한 건과 119671 세 건이다.',where=DISC,prefix='Q'),
 screen('discover-ch6-alerts','6장 실습의 경보 네 건(시간 범위 01:08~01:09).'),
 table(['실습','Windows 기록','Wazuh'],[
 ['lsass.exe 읽기','Sysmon 10 24189 · 4104','4104 → 91815(4). Sysmon 10 경보 없음'],
 ['웹 요청 세 번','Sysmon 3 24190~24192','Sysmon 3 경보 없음. web 쪽 119671(5) 세 건'],
 ['DNS 질의 두 번','Sysmon 22 24038 · 24011','경보 없음']],[30,45,52]),
 fig('guid','도식 6-4. 하나의 PowerShell이 남긴 기록.'),
 p('경보는 Get-Process라는 글자와 숫자 IP Host 헤더에서 났다. lsass.exe 접근, 연결, 이름 질의는 경보가 아니었다. 조사할 때는 경보 하나에서 프로세스(ProcessId, ProcessGuid)를 찾고, 그 프로세스의 Sysmon 10 · 3 · 22를 이벤트 뷰어나 archives에서 모은다.'),
 box('blind','Sysmon 3 · 10 · 22는 기본 규칙에서 대부분 경보가 되지 않는다. 경보 수가 적다고 활동이 적은 것이 아니다. 경보는 조사의 시작점으로 쓴다.'))

b.section('6.7  원상복구',
 p('이 장은 파일을 만들거나 설정을 바꾸지 않았다. 기준값이 그대로인지 확인한다. 이벤트 로그는 지우지 않는다.'),
 c("Get-ItemProperty 'HKLM:\\SYSTEM\\CurrentControlSet\\Control\\Lsa' | Format-List RunAsPPL\nGet-Service WazuhSvc,Sysmon64 | Format-Table Name,Status\nGet-MpComputerStatus | Format-List RealTimeProtectionEnabled,IsTamperProtected",'LSA 보호, 센서, Defender가 기준값과 같은지 확인한다.','C06-01 · C06-04와 같은 명령이다.','RunAsPPL 2, 두 서비스 Running, Defender 두 값 True이다.',where=WPS),
 table(['점검 항목','확인'],[
 ['RunAsPPL 2(바꾸지 않았음)',''],
 ['WazuhSvc · Sysmon64 Running',''],
 ['Defender 실시간 보호 · 변조 방지 True',''],
 ['만든 파일 없음',''],
 ['사건 노트에 $PID, Sysmon 10 · 3 · 22 기록 번호, 119671의 remote_port를 적었다','']],[90,37]))

b.section('6장 정리',
 h('핵심 정리'),ul(
 'lsass.exe의 보호는 RunAsPPL 값과 System · Wininit 12의 시작 기록으로 확인한다. 설정값만으로는 지금 보호되는지 알 수 없다.',
 'Sysmon 10의 GrantedAccess는 받은 권한이다. 0x1000은 평소에도 많다. 메모리 읽기(0x10)가 든 권한이 덤프와 관련된다.',
 '보호된 lsass.exe가 거부한 열기는 Sysmon 10에 남지 않는다. 기록이 없다고 시도가 없었던 것은 아니다.',
 '반복 연결은 같은 ProcessGuid, 같은 목적지, 일정한 간격, 같은 응답 크기로 판단한다. web 서버 쪽 기록과는 출발 포트로 잇는다.',
 'Sysmon 22는 성공(0)과 실패(9002)를 모두 남긴다. 같은 프로세스의 같은 이름은 다시 남지 않으므로 횟수로 쓰지 않는다.',
 '이 장의 경보는 91815와 119671뿐이었다. Sysmon 3 · 10 · 22는 이벤트 뷰어와 archives에서 찾는다.'),
 h('확인 문제'),ol(
 'RunAsPPL이 2인데 마지막 부팅 시각에 Wininit 12가 없다. lsass.exe는 보호되고 있는가?',
 'Sysmon 10에서 svchost.exe가 lsass.exe를 0x1000으로 연 기록이 수백 건이다. 침입 흔적인가?',
 '보호된 lsass.exe를 덤프하려다 실패한 시도를 Sysmon 10으로 찾을 수 있는가?',
 'Sysmon 3의 SourceIp는 172.30.70.2이고 ModSecurity의 remote_address는 10.20.70.10이다. 같은 연결인지 무엇으로 확인하는가?',
 '같은 PowerShell 창에서 같은 이름을 다섯 번 물었는데 Sysmon 22가 한 건이다. 질의가 한 번이었다고 할 수 있는가?',
 'Discover에서 Sysmon 3 · 10 · 22 경보가 없다. 이 PC에서 lsass.exe 접근과 외부 연결이 없었다고 할 수 있는가?'),
 h('확인 문제 해설'),ol(
 '보호되지 않는다. 설정값은 다음 부팅에 적용된다. 지금 실행 중인 lsass.exe는 시작 기록으로 판단한다.',
 '아니다. 평소에도 서비스와 Defender가 제한된 정보 조회 권한으로 연다. 처음 보는 프로그램, 사용자 폴더의 프로그램, 메모리 읽기가 든 권한을 찾는다.',
 '찾을 수 없다. 거부된 열기는 기록되지 않았다. 덤프 도구의 실행(Sysmon 1), 만든 파일(Sysmon 11), Defender 기록을 함께 본다.',
 '출발 포트(50650)와 목적지 10.20.32.80:8080, 시각으로 확인한다. 두 PC의 시계가 어긋날 수 있으므로 포트가 더 정확하다.',
 '할 수 없다. 같은 프로세스의 같은 이름은 다시 기록되지 않았다. 횟수는 DNS 서버 로그나 연결 기록으로 본다.',
 '할 수 없다. 이 이벤트들은 경보가 되지 않았을 뿐이다. 이벤트 뷰어나 archives에서 eventID로 찾는다.'),
 h('더 읽을거리'),
 p('LSA 보호(RunAsPPL)의 값과 확인 방법을 설명한다.'),
 link('Microsoft Learn · Configure added LSA protection','https://learn.microsoft.com/windows-server/security/credentials-protection-and-management/configuring-additional-lsa-protection'),
 p('프로세스 접근 권한 비트의 이름과 값이다.'),
 link('Microsoft Learn · Process Security and Access Rights','https://learn.microsoft.com/windows/win32/procthread/process-security-and-access-rights'),
 p('이 장의 동작에 해당하는 MITRE ATT&CK 기법이다.'),
 link('MITRE ATT&CK · T1003.001 LSASS Memory','https://attack.mitre.org/techniques/T1003/001/'),
 link('MITRE ATT&CK · T1071.001 Web Protocols','https://attack.mitre.org/techniques/T1071/001/'),
 link('MITRE ATT&CK · T1071.004 DNS','https://attack.mitre.org/techniques/T1071/004/'))

b.section('6장 참고 자료',
 h('[1] xOC Range Core 릴리스'),
 p('이 장의 실측에 쓴 Core 릴리스이다. 6장을 위해 Core를 바꾸지 않았다.'),
 link('xOC Range Core 릴리스 · '+RELEASE,'https://github.com/mrgrit/hack_ir_release/releases'),
 h('[2] Sysmon'),
 link('Microsoft Learn · Sysmon','https://learn.microsoft.com/sysinternals/downloads/sysmon'))

if __name__=='__main__':
    b.save()
