"""REV02 chapter 7 (book 2): log clearing and the protection features. Every output quoted here was measured on the
xoc-core VM (192.168.0.37, release xocrange-core-20261206-31f7b16, 2026-12-07 03:23 KST). Measurements and incidents
are in editorial/rev02/chapter07-measure.md, the plan in chapter07-plan.md."""
from rev02_common import *
b=Chapter(7,'로그 삭제와 보호 기능의 대응');c=b.command
fig=lambda name,cap:image(f'assets/figures/rev02/chapter07/{name}.png',cap)
from chapter07_screens import screen, ref
RELEASE='xocrange-core-20261206-31f7b16'
WPS='Windows 실습 PC · 관리자 PowerShell';DISC='독자 PC · Discover';SIEM='siem 컨테이너 · 셸'
DEF="'Microsoft-Windows-Windows Defender/Operational'"
EVD="ForEach-Object {\n    $d = @{}\n    ([xml]$_.ToXml()).Event.EventData.Data | ForEach-Object { $d[$_.Name] = $_.'#text' }\n"

b.section('7장  로그 삭제와 보호 기능의 대응',
 p('침입자는 일을 마치면 흔적을 지우려 한다. Windows에서 가장 쉬운 방법은 이벤트 로그를 비우는 것이다. 또 백신이 방해되면 끄거나 예외를 만들려 한다. 이 장에서는 이 두 동작이 어떤 기록을 남기는지 본다.'),
 p('먼저 원본 로그를 파일로 보존한다. 그 다음 Application과 Security 로그를 실제로 지운다. 지운 뒤 Windows와 Core에 무엇이 남는지 확인한다. 이어서 Defender가 시험용 파일(EICAR)을 탐지하고 격리하는 과정을 기록으로 따라간다. 마지막으로 Defender 설정이 바뀔 때 남는 기록을 읽는다.'),
 h('학습 목표'),ul('로그를 지우기 전에 EVTX 파일로 보존하고 SHA-256 해시를 남긴다.','Security 1102와 System 104를 읽고, 지운 프로세스를 Sysmon 1과 ClientProcessId로 찾는다.','지운 뒤에도 Core archives에 남은 기록을 찾는다.','Defender의 탐지(1116)와 조치(1117)를 구분하고, Wazuh 경보 수준의 차이를 설명한다.','Defender 설정 변경 기록(5007)을 읽고 평소 기록과 구분한다.'),
 fig('roadmap','도식 7-1. 7장 학습 순서.'),
 h('준비와 완료 기준'),
 table(['항목','내용'],[
 ['실행 위치','Windows 실습 PC의 관리자 PowerShell과 이벤트 뷰어, siem 컨테이너 셸, 독자 PC의 Discover'],
 ['선행 조건','6장을 마쳤다. Core가 '+RELEASE+' 이상이다.'],
 ['소요 시간','약 40분'],
 ['완료 기준','7.7의 점검표를 모두 확인한다.'],
 ['결과가 다를 때','각 절의 "결과가 다를 때"와 부록 B를 따른다.']],[29,98]),
 box('field','이 장은 Windows 실습 PC의 Application 로그와 Security 로그를 실제로 지운다. 지운 로그는 되돌릴 수 없다. 7.2의 보존을 먼저 한다. 업무용 PC에서는 하지 않는다. EICAR 파일은 바이러스가 아니라 백신 시험용으로 정한 문자열이다. Defender는 켠 채로 진행하고 끄지 않는다.'),
 brk=True,level='chapter')

b.section('7.1  실습 전 기준값',
 p('1장 1.6과 같이 Windows 화면에서 관리자 PowerShell을 연다. 이 장의 명령은 모두 이 창 하나에서 실행한다. 지운 뒤에 비교할 수 있도록 로그의 크기와 기록 수를 먼저 적는다.'),
 c("hostname\n$PID\nGet-WinEvent -ListLog Security,System,Application,"+DEF+" |\n  Format-Table LogName,LogMode,MaximumSizeInBytes,RecordCount -AutoSize",'컴퓨터 이름, 이 창의 프로세스 번호, 네 로그의 크기와 기록 수를 확인한다.','-ListLog는 로그의 설정과 상태를 출력한다. LogMode Circular는 최대 크기에 이르면 오래된 기록부터 덮어쓴다는 뜻이다. MaximumSizeInBytes는 최대 크기(바이트)이다.','OFFICE-WIN01, 숫자 하나, 네 줄이 나온다. 책의 실행 결과는 아래 표와 같다. 기록 수는 PC마다 다르다.',where=WPS),
 table(['LogName','LogMode','MaximumSizeInBytes','RecordCount'],[
 ['Security','Circular','20971520','3776'],
 ['System','Circular','20971520','633'],
 ['Application','Circular','20971520','367'],
 ['…Windows Defender/Operational','Circular','1052672','340']],[46,24,33,24]),
 p('책의 실행에서 $PID는 8688이었다. Security · System · Application은 20MB, Defender 로그는 1MB이다. Defender 로그는 작아서 하루 남짓한 기록만 담겨 있었다(가장 오래된 기록이 전날 06:33). 오래된 Defender 기록은 Core에서 찾아야 한다.'),
 c("Select-String -Path 'C:\\Program Files (x86)\\ossec-agent\\ossec.conf' -Pattern '<location>' |\n  ForEach-Object { $_.Line.Trim() }",'Wazuh 에이전트가 읽는 채널을 확인한다.','Select-String은 파일에서 글자를 찾는다. <location>은 에이전트가 읽는 로그 이름이다.','아래 일곱 줄이 나온다.',where=WPS),
 code('<location>Application</location>\n<location>Security</location>\n<location>System</location>\n<location>active-response\\active-responses.log</location>\n<location>Microsoft-Windows-Sysmon/Operational</location>\n<location>Microsoft-Windows-PowerShell/Operational</location>\n<location>Microsoft-Windows-Windows Defender/Operational</location>'),
 p('이 장에서 쓰는 Security, System, Application, Defender 로그를 모두 에이전트가 읽는다. 에이전트가 읽은 기록은 Manager로 가서 archives에 남는다.'),
 c("Get-MpComputerStatus | Format-List RealTimeProtectionEnabled,IsTamperProtected,AntivirusSignatureVersion\n$start = Get-Date\n$dir = 'C:\\Windows\\Temp\\book2_ch07'\nNew-Item -ItemType Directory -Path $dir | Format-List FullName",'Defender 상태를 확인하고, 시작 시각과 실습 폴더를 만든다.','RealTimeProtectionEnabled는 실시간 보호, IsTamperProtected는 변조 방지(다른 프로그램이 Defender 설정을 바꾸지 못하게 하는 기능)이다. $dir은 이 장의 파일을 둘 폴더이다.','두 값이 True, 서명 버전 하나, FullName C:\\Windows\\Temp\\book2_ch07이 나온다. 책의 실행에서 서명 버전은 1.437.1.0이었다.',where=WPS))

b.section('7.2  지우기 전에 보존',
 p('사고를 조사할 때 원본 로그는 가장 먼저 보존한다. 침입자가 지우기 전에, 또는 Circular 설정 때문에 덮어쓰이기 전에 파일로 떠 둔다. wevtutil epl(export-log)은 로그를 EVTX 파일로 내보낸다.'),
 c('wevtutil epl Security "$dir\\Security.evtx"\nwevtutil epl Application "$dir\\Application.evtx"\nGet-ChildItem -LiteralPath $dir | Format-Table Name,Length -AutoSize','Security와 Application 로그를 EVTX 파일로 내보낸다.','wevtutil은 Windows의 이벤트 로그 명령이다. epl 다음에 로그 이름과 저장할 파일을 쓴다. 관리자 권한이 필요하다. Length는 파일 크기(바이트)이다.','오류 없이 끝나고 두 파일이 나온다. 책의 실행에서 Security.evtx는 3215360바이트였다.',where=WPS),
 c("Get-FileHash -LiteralPath \"$dir\\Security.evtx\",\"$dir\\Application.evtx\" -Algorithm SHA256 |\n  Format-Table Hash,Path -AutoSize",'두 파일의 SHA-256 해시를 계산한다.','해시는 파일 내용으로 계산한 고정 길이 값이다. 한 바이트만 달라도 값이 바뀐다. 나중에 같은 명령으로 다시 계산해 사본이 바뀌지 않았음을 보인다.','64자리 값 두 개가 나온다.',where=WPS),
 code('Hash                                                             Path\n----                                                             ----\nD260495440ECC6F6729F08C3C8174CFF1C4573EF1DC6713473ACD228B8D03181 C:\\Windows\\Temp\\book2_ch07\\Security.evtx\nB4C98FEACFBDB3900D3ECDDC9A7586605F5F33BE5EA30D15F098E958CE926CE7 C:\\Windows\\Temp\\book2_ch07\\Application.evtx'),
 p('해시 값과 계산한 시각을 사건 노트에 적는다. 값은 PC마다 다르다.'),
 c("$c = Get-WinEvent -Path \"$dir\\Security.evtx\"\n$c.Count\n$c | Measure-Object RecordId -Minimum -Maximum | Format-List Minimum,Maximum",'내보낸 사본을 열어 기록 수와 기록 번호 범위를 확인한다.','-Path는 로그 이름 대신 EVTX 파일을 읽는다. Measure-Object는 RecordId의 최솟값과 최댓값을 구한다.','C07-01의 Security RecordCount와 같은 수가 나온다. 책의 실행에서는 3776, 1, 3776이었다.',where=WPS),
 p('사본은 이벤트 뷰어의 동작 → 저장된 로그 열기로도 열 수 있다. 사본은 원본 로그와 별개의 파일이다. 원본을 지워도 사본은 그대로이다.'),
 h('결과가 다를 때'),
 p('wevtutil이 Access is denied를 내면 관리자 PowerShell이 아니다. 1장 1.6을 다시 따른다. 파일이 이미 있다는 오류가 나면 다른 이름으로 저장한다.'))

b.section('7.3  로그 삭제와 남는 기록',
 box('predict','Security 로그를 지우면 Security 로그는 0건이 될까? Application 로그를 지운 기록은 어느 로그에 남을까? Core에 이미 간 기록은 어떻게 될까?'),
 c('wevtutil cl Application\nwevtutil cl Security','Application 로그와 Security 로그를 지운다.','cl(clear-log)은 로그의 기록을 모두 지운다. 되돌릴 수 없다. 7.2의 보존을 마쳤는지 먼저 확인한다.','아무것도 출력하지 않고 끝난다.',where=WPS),
 c("Get-WinEvent -LogName Security | Format-Table TimeCreated,Id,RecordId -AutoSize\nGet-WinEvent -FilterHashtable @{ LogName='System'; Id=104; StartTime=$start } |\n  Format-List TimeCreated,RecordId,Message",'지운 뒤 Security 로그에 남은 기록과 System 로그의 104를 본다.','104는 Security가 아닌 로그를 지웠을 때 System 로그에 남는다.','Security에는 1102 한 줄이 나온다. System 104는 The Application log file was cleared.이다.',where=WPS),
 code('TimeCreated            Id RecordId\n-----------            -- --------\n12/7/2026 3:23:15 AM 1102     3777\n\nTimeCreated : 12/7/2026 3:23:15 AM\nRecordId    : 634\nMessage     : The Application log file was cleared.'),
 p('Security 로그는 0건이 되지 않았다. 지운 직후 1102(The audit log was cleared) 한 건이 새로 남았다. 기록 번호는 1로 돌아가지 않고 3777로 이어졌다. 몇 초 뒤부터는 4624 같은 새 기록이 그 뒤에 쌓인다. Application을 지운 기록은 System 로그의 104로 남았다.'),
 screen('ev-1102','Security 1102 · 감사 로그 삭제.'),
 screen('ev-104','System 104 · Application 로그 삭제.'),
 h('누가 지웠는가'),
 c("$e = Get-WinEvent -FilterHashtable @{ LogName='Security'; Id=1102 } -MaxEvents 1\n([xml]$e.ToXml()).Event.UserData.InnerXml",'1102의 원본 XML에서 지운 계정과 프로세스를 본다.','1102는 EventData 대신 UserData에 값을 담는다. InnerXml은 그 안의 XML을 글자로 출력한다.','한 줄의 XML이 나온다. 아래는 보기 좋게 줄을 나눈 것이다.',where=WPS),
 code('<LogFileCleared xmlns="http://manifests.microsoft.com/win/2004/08/windows/eventlog">\n  <SubjectUserSid>S-1-5-21-2997959811-1387219753-2904707526-1000</SubjectUserSid>\n  <SubjectUserName>Docker</SubjectUserName>\n  <SubjectDomainName>OFFICE-WIN01</SubjectDomainName>\n  <SubjectLogonId>0x38eb0</SubjectLogonId>\n  <ClientProcessId>4476</ClientProcessId>\n  <ClientProcessStartKey>1407374883554325</ClientProcessStartKey>\n</LogFileCleared>'),
 p('SubjectUserName과 SubjectLogonId는 지운 계정과 로그온 세션이다. ClientProcessId는 지운 프로세스의 번호이다. 이벤트 뷰어의 일반 탭에는 ClientProcessId가 보이지 않는다. 자세히 탭이나 XML로 본다. Sysmon 로그는 지우지 않았으므로 이 프로세스의 실행 기록이 남아 있다.'),
 c("Get-WinEvent -FilterHashtable @{ LogName='Microsoft-Windows-Sysmon/Operational'; Id=1; StartTime=$start } |\n  Where-Object Message -like '*wevtutil*' | Sort-Object RecordId |\n  "+EVD+"    '{0} {1} {2} {3}' -f $_.RecordId,$d.ProcessId,$d.ParentProcessId,$d.CommandLine\n  }",'이 장에서 실행한 wevtutil의 Sysmon 1 기록을 본다.','6장 C06-11과 같은 방법으로 필드를 꺼낸다. 칸은 기록 번호, 프로세스 번호, 부모 프로세스 번호, 명령줄이다.','네 줄이 나온다. 책의 실행 결과는 아래와 같다.',where=WPS),
 code('25133 8740 8688 "C:\\WINDOWS\\system32\\wevtutil.exe" epl Security C:\\Windows\\Temp\\book2_ch07\\Security.evtx\n25135 1968 8688 "C:\\WINDOWS\\system32\\wevtutil.exe" epl Application C:\\Windows\\Temp\\book2_ch07\\Application.evtx\n25137 6328 8688 "C:\\WINDOWS\\system32\\wevtutil.exe" cl Application\n25138 4476 8688 "C:\\WINDOWS\\system32\\wevtutil.exe" cl Security'),
 p('25138의 프로세스 번호 4476이 1102의 ClientProcessId와 같다. 부모 8688은 이 창이다. 지운 명령, 실행한 창, 계정이 모두 이어진다.'),
 fig('clear','도식 7-2. Security 로그를 지운 프로세스 찾기.'),
 box('blind','로그를 지우는 방법은 wevtutil만이 아니다. 이벤트 뷰어의 로그 지우기, PowerShell의 Clear-EventLog, Windows API도 같은 1102 · 104를 남긴다. 반대로 EventLog 서비스를 멈추거나 로그 파일을 직접 건드리는 방법은 1102를 남기지 않을 수 있다. 그때는 서비스 중지 기록(System 7036 등)과 기록 번호의 공백을 본다.'),
 h('Discover에서 확인'),
 c('agent.name:"office-win01" and rule.id:("63103" or "63104")','로그 삭제 경보를 찾는다.','63103은 1102, 63104는 104에서 나는 규칙이다. 시간 범위는 실습한 2분이다.','두 건이 나온다.',where=DISC,prefix='Q'),
 screen('discover-clear','로그 삭제 경보 두 건.'),
 screen('discover-63103-fields','63103 · 1102 3777의 필드.',110),
 p('63103(The audit log was cleared)과 63104(A Windows log file was cleared)는 수준 5이다. rule.mitre.technique은 Indicator Removal이다. data.win.system.message에 지운 계정이 들어 있다. ClientProcessId는 message에 없다. 프로세스는 Windows 쪽 XML이나 archives의 원본에서 찾는다.'),
 h('Core에 남은 기록'),
 p('에이전트는 지우기 전에 이미 Security 기록을 Manager로 보냈다. C01-02로 siem 컨테이너 셸에 들어가 지우기 직전의 기록을 찾는다. 기록 번호는 C07-06의 최댓값으로 바꾼다.'),
 c("grep -rh '\"eventRecordID\":\"3776\"' /var/ossec/logs/archives/ \\\n  | grep office-win01 | grep '\"channel\":\"Security\"' | head -n 1 \\\n  | python3 -m json.tool | grep -E '\"(eventID|eventRecordID|systemTime)\"'\nexit",'Manager가 받은 Security 3776을 archives에서 찾는다.','6장 C06-09와 같은 형식이다. 기록 번호는 로그마다 따로 매기므로 channel로 Security만 남긴다.','아래 세 줄이 나온다.',where=SIEM),
 code('                "eventID": "4672",\n                "systemTime": "2026-12-06T18:13:09.2158575Z",\n                "eventRecordID": "3776",'),
 p('Windows 원본에서 지운 기록이 Core에는 남아 있다. 책의 실행에서 archives에는 office-win01의 Security 기록 1502건(2144~3776번)이 있었다. archives는 Manager가 받은 것만 담으므로 모든 번호가 있지는 않다.'),
 fig('remain','도식 7-3. 지운 뒤 Security 기록이 남은 곳.'),
 h('결과가 다를 때'),
 p('Security에 1102가 없고 0건이면 C07-07이 오류로 끝났는지 본다. Discover에 두 경보가 없으면 시간 범위를 15분으로 넓힌다. archives에서 3776이 나오지 않으면 C07-06의 최댓값을 다시 확인한다.'))

b.section('7.4  Defender 탐지와 조치',
 p('EICAR 파일은 여러 백신 회사가 합의한 시험용 문자열이다. 실행해도 아무 일도 하지 않는다. 백신은 이 문자열을 악성코드처럼 탐지한다. 이 실습은 이 문자열을 파일로 써서 Defender의 탐지와 조치 기록을 만든다.'),
 box('predict','EICAR 파일을 쓰면 Defender는 바로 지울까? 탐지 기록과 조치 기록은 같은 시각에 남을까?'),
 c("$t = Get-Date\n$p1 = 'X5O!P%@AP[4\\PZX54(P^)7CC)7}$EI'\n$p2 = 'CAR-STANDARD-ANTIVIRUS-TEST-FILE!$H+H*'\nSet-Content -LiteralPath \"$dir\\eicar-test.txt\" -Value ($p1 + $p2) -NoNewline -Encoding ASCII\nStart-Sleep -Seconds 8\nTest-Path -LiteralPath \"$dir\\eicar-test.txt\"",'EICAR 문자열을 파일로 쓰고 8초 뒤 파일이 있는지 본다.','문자열을 두 변수로 나눈 것은 이 교재와 명령 파일이 백신에 걸리지 않게 하려는 것이다. 작은따옴표 안의 $는 변수가 아니라 글자이다. -NoNewline은 줄바꿈을 붙이지 않는다. Test-Path는 파일이 있으면 True이다.','오류 없이 써지고 True가 나온다. 파일이 아직 있다.',where=WPS),
 c("Start-Sleep -Seconds 30\nGet-WinEvent -FilterHashtable @{ LogName="+DEF+"; Id=1116,1117; StartTime=$t } |\n  Sort-Object RecordId |\n  "+EVD+"    '== {0} {1}' -f $_.Id,$_.TimeCreated\n    [pscustomobject]$d | Format-List 'Threat Name','Path','Process Name','Action Name','Error Code'\n  }\nTest-Path -LiteralPath \"$dir\\eicar-test.txt\"",'30초 기다린 뒤 Defender의 1116 · 1117을 읽고 파일을 다시 확인한다.','1116은 탐지, 1117은 조치 결과이다. Defender의 필드 이름에는 빈칸이 있어 작은따옴표로 감싼다.','두 기록이 나오고 마지막에 False가 나온다.',where=WPS),
 code('== 1116 12/7/2026 3:23:19 AM\nThreat Name  : Virus:DOS/EICAR_Test_File\nPath         : file:_C:\\Windows\\Temp\\book2_ch07\\eicar-test.txt\nProcess Name : C:\\Windows\\System32\\WindowsPowerShell\\v1.0\\powershell.exe\nAction Name  : Not Applicable\nError Code   : 0x00000000\n\n== 1117 12/7/2026 3:23:40 AM\nThreat Name  : Virus:DOS/EICAR_Test_File\nPath         : file:_C:\\Windows\\Temp\\book2_ch07\\eicar-test.txt\nProcess Name : C:\\Windows\\System32\\WindowsPowerShell\\v1.0\\powershell.exe\nAction Name  : Quarantine\nError Code   : 0x00000000\n\nFalse'),
 p('1116은 파일을 쓴 지 1초 안에 남았다. Action Name은 Not Applicable이다. 탐지만 했고 아직 조치하지 않았다는 뜻이다. 8초 뒤에도 파일은 있었다. 1117은 21초 뒤에 남았고 Action Name은 Quarantine(격리)이다. 그 뒤 파일이 사라졌다.'),
 screen('ev-1116','Defender 1116 · 탐지.'),
 screen('ev-1117','Defender 1117 · 격리.'),
 fig('defender','도식 7-4. 탐지에서 격리까지(책의 실행, KST).'),
 c("Get-MpThreatDetection | Sort-Object InitialDetectionTime -Descending | Select-Object -First 1 |\n  Format-List DetectionID,InitialDetectionTime,ActionSuccess,ThreatStatusID,RemediationTime,Resources\nGet-MpThreat | Format-List ThreatName,IsActive,DidThreatExecute",'Defender가 보관한 탐지 내역과 위협 상태를 본다.','Get-MpThreatDetection은 탐지 한 건마다 한 항목이다. ThreatStatusID 3은 격리됨이다. IsActive는 위협이 아직 활성 상태인지를 뜻한다.','아래와 같다.',where=WPS),
 code('DetectionID          : {24835ECF-E324-44B2-9F53-64D6223D3023}\nInitialDetectionTime : 12/7/2026 3:23:19 AM\nActionSuccess        : True\nThreatStatusID       : 3\nRemediationTime      : 12/7/2026 3:23:40 AM\nResources            : {file:_C:\\Windows\\Temp\\book2_ch07\\eicar-test.txt}\n\nThreatName       : Virus:DOS/EICAR_Test_File\nIsActive         : False\nDidThreatExecute : True'),
 p('DetectionID가 1116 · 1117의 Detection ID와 같다. 두 기록은 이 값으로 잇는다. DidThreatExecute는 True로 나왔지만 이 파일은 텍스트이고 실행하지 않았다. 실행 여부는 이 값 하나로 판단하지 않고, 그 파일을 실행한 Sysmon 1이 있는지로 본다.'),
 box('blind','1116만 보고 "Defender가 막았다"고 쓰면 안 된다. 1116은 탐지이고 조치는 1117에서 확인한다. 1117이 없거나 Error Code가 0이 아니면 파일이 남아 있을 수 있다. 1118(조치 실패)과 1119(심각한 조치 실패)도 함께 찾는다.'),
 h('Discover에서 확인'),
 c('agent.name:"office-win01" and rule.id:("62123" or "62124")','Defender 탐지와 조치의 경보를 찾는다.','62123은 1116, 62124는 1117에서 나는 규칙이다.','두 건이 나온다.',where=DISC,prefix='Q'),
 screen('discover-defender','Defender 경보 두 건.'),
 screen('discover-62124-fields','62124 · 1117의 필드.',110),
 table(['기록','Wazuh','수준','뜻'],[
 ['1116 탐지','62123','12','악성으로 판단한 파일이 있다'],
 ['1117 조치','62124','3','조치했다(이번에는 Quarantine)'],
 ['1118 조치 실패','62125','8','조치하지 못했다'],
 ['1119 심각한 오류','62126','14','조치 중 심각한 오류가 났다']],[26,22,16,63]),
 p('탐지 경보는 수준 12, 조치 경보는 수준 3이다. 경보 수준만 보면 조치 결과를 놓친다. 62123을 보면 같은 detection ID의 62124가 있는지 바로 찾는다. 필드 이름에 빈칸이 있어(action Name 등) Discover 검색창에서는 쓰기 어렵다. 경보를 펼쳐 읽는다. 규칙 설명의 빈 괄호 ()도 같은 이유이다. 규칙은 processName 필드를 넣으려 하지만 실제 필드 이름은 process Name이다.'),
 h('결과가 다를 때'),
 p('C07-12에서 오류가 나고 파일이 써지지 않으면 Defender가 쓰는 순간 막은 것이다. C07-13에 1116 · 1117이 바로 나온다. 1117이 없으면 30초 더 기다린 뒤 다시 실행한다.'))

b.section('7.5  Defender 설정 변경 기록',
 p('침입자는 Defender를 끄거나 예외 폴더를 추가하려 한다. 설정이 바뀌면 Defender 로그에 5007이 남는다. 실시간 보호를 끄면 5001이 남는다. 이 장은 Defender를 끄지 않는다. 이미 남아 있는 5007을 읽는다.'),
 c("Get-WinEvent -FilterHashtable @{ LogName="+DEF+"; Id=5007 } -MaxEvents 1 |\n  Format-List TimeCreated,RecordId,Message",'가장 최근의 5007을 읽는다.','5007의 Message에 바뀐 레지스트리 값의 이전 값(Old value)과 새 값(New value)이 있다.','아래와 비슷하다.',where=WPS),
 code('TimeCreated : 12/7/2026 3:24:11 AM\nRecordId    : 347\nMessage     : Microsoft Defender Antivirus Configuration has changed. If this is an unexpected event you should review the\n              settings as this may be the result of malware.\n               Old value: HKLM\\SOFTWARE\\Microsoft\\Windows Defender\\SpyNet\\LastMAPSFailureTimeString = 2026-12-06T18:23:40Z\n               New value: HKLM\\SOFTWARE\\Microsoft\\Windows Defender\\SpyNet\\LastMAPSFailureTimeString = 2026-12-06T18:24:10Z'),
 p('바뀐 것은 LastMAPSFailureTimeString이다. MAPS는 Defender의 클라우드 조회이다. 인터넷이 없는 실습망에서 조회가 실패할 때마다 실패 시각이 갱신되고 5007이 남는다. 7.1 직전의 Defender 기록 400건 중 291건이 5007이었다.'),
 c("Get-WinEvent -FilterHashtable @{ LogName="+DEF+"; Id=5000,5001,5004,5010,5012 } -ErrorAction SilentlyContinue |\n  Measure-Object | Format-List Count\nGet-MpPreference | Format-List DisableRealtimeMonitoring,ExclusionPath",'보호 기능을 끈 기록이 있는지, 지금 예외 폴더가 있는지 본다.','5001은 실시간 보호 꺼짐, 5004는 실시간 보호 설정 변경, 5010 · 5012는 스파이웨어 · 바이러스 검사 꺼짐이다. 5000은 실시간 보호 켜짐이다. ExclusionPath는 검사하지 않는 경로이다.','Count 0, DisableRealtimeMonitoring False, ExclusionPath 빈 값이다.',where=WPS),
 table(['Defender 기록','뜻','Wazuh'],[
 ['5000','실시간 보호 켜짐','62151(3)'],
 ['5001','실시간 보호 꺼짐','62152(5)'],
 ['5007','설정 변경','62154(5)']],[30,50,47]),
 p('Defender 로그는 1MB이고 5007이 계속 쌓인다. 끈 기록(5001)이 며칠 지나면 Windows에서는 사라질 수 있다. 에이전트가 이 로그를 읽으므로 Core의 경보와 archives에서 찾는다.'),
 box('blind','이 PC의 5007은 대부분 MAPS 실패 시각 갱신이다. 같은 62154 경보가 실습 1분 동안 다섯 번 났다. 62154의 개수가 아니라 Message의 레지스트리 경로를 본다. Exclusions, DisableRealtimeMonitoring, TamperProtection이 들어간 5007이 조사 대상이다. 변조 방지가 켜져 있으면 관리자도 PowerShell로 이 값들을 바꿀 수 없다.'),
 h('결과가 다를 때'),
 p('Count가 0이 아니면 이 PC에서 누군가 보호 기능을 바꾼 적이 있다. 해당 기록의 TimeCreated를 사건 노트에 적고 부록 B를 따른다. ExclusionPath에 값이 있으면 그 경로가 검사에서 빠져 있다.'))

b.section('7.6  경보 한눈에',
 p('Discover의 시간 범위를 실습한 2분으로 좁히고 이 장의 경보를 한 번에 찾는다. 책의 실행은 03:23~03:25(KST)였다.'),
 c('agent.name:"office-win01" and rule.id:("63103" or "63104" or "62123" or "62124" or "62154")','이 장의 실습이 만든 경보를 모두 본다.','로그 삭제 두 규칙, Defender 탐지 · 조치 · 설정 변경 세 규칙을 고른다.','아홉 건이 나온다. 62154가 다섯 건이다.',where=DISC,prefix='Q'),
 screen('discover-ch7-alerts','7장 실습의 경보 아홉 건(시간 범위 03:23~03:25).'),
 table(['실습','Windows 기록','Wazuh'],[
 ['EVTX 내보내기','Sysmon 1 25133 · 25135','경보 없음'],
 ['Application 지우기','System 104 634 · Sysmon 1 25137','63104(5)'],
 ['Security 지우기','Security 1102 3777 · Sysmon 1 25138','63103(5)'],
 ['EICAR 파일 쓰기','Defender 1116 342','62123(12)'],
 ['Defender 격리','Defender 1117 345','62124(3)'],
 ['(MAPS 실패)','Defender 5007','62154(5) 다섯 건']],[30,50,47]),
 p('wevtutil 실행(Sysmon 1)은 경보가 아니었다. 경보는 지운 결과(1102 · 104)에서 났다. 조사할 때는 63103에서 시각을 잡고, Windows에서 1102의 ClientProcessId와 Sysmon 1로 지운 프로세스를 찾는다.'))

b.section('7.7  원상복구',
 p('실습 폴더를 지우고 기준값과 비교한다. 지운 로그는 되돌리지 않는다. 사본의 해시를 사건 노트에 적었는지 먼저 확인한다.'),
 c("Remove-Item -LiteralPath $dir -Recurse\nTest-Path -LiteralPath $dir\nGet-Service WazuhSvc,Sysmon64,WinDefend | Format-Table Name,Status\nGet-MpComputerStatus | Format-List RealTimeProtectionEnabled,IsTamperProtected",'실습 폴더를 지우고 센서와 Defender 상태를 확인한다.','Remove-Item -Recurse는 폴더와 안의 파일을 지운다. 격리된 EICAR 파일은 Defender가 보관하다가 정리한다.','False, 세 서비스 Running, 두 값 True이다.',where=WPS),
 table(['점검 항목','확인'],[
 ['Security.evtx · Application.evtx의 SHA-256을 사건 노트에 적었다',''],
 ['Security 1102 · System 104의 기록 번호와 ClientProcessId를 적었다',''],
 ['Defender 1116 · 1117의 시각과 Detection ID를 적었다',''],
 ['WazuhSvc · Sysmon64 · WinDefend Running',''],
 ['Defender 실시간 보호 · 변조 방지 True',''],
 ['C:\\Windows\\Temp\\book2_ch07 없음','']],[90,37]))

b.section('7장 정리',
 h('핵심 정리'),ul(
 '로그를 지우기 전에 wevtutil epl로 EVTX 사본을 만들고 SHA-256을 남긴다. 사본은 원본을 지워도 그대로이다.',
 'Security를 지우면 1102가, 다른 로그를 지우면 System 104가 남는다. 기록 번호는 이어진다.',
 '1102의 ClientProcessId와 Sysmon 1의 ProcessId로 지운 프로세스와 그 부모를 찾는다.',
 '에이전트가 이미 보낸 기록은 Core archives에 남는다. 원본을 지워도 중앙 수집본으로 조사한다.',
 'Defender 1116은 탐지, 1117은 조치이다. 이번에는 탐지 21초 뒤 격리했다. Wazuh 수준은 12와 3으로 다르다.',
 '5007은 평소에도 많다. Message의 레지스트리 경로로 보호 기능 변경인지 판단한다.'),
 h('확인 문제'),ol(
 'Security 로그를 지운 뒤 RecordCount가 1이다. 이 한 건은 무엇이고 기록 번호는 몇부터 시작하는가?',
 'Application 로그를 지운 기록을 Application 로그에서 찾았는데 없다. 어디서 찾아야 하는가?',
 '1102에서 누가 지웠는지는 알았다. 어떤 프로그램으로 지웠는지는 무엇으로 확인하는가?',
 'Windows의 Security 로그를 지웠다. 지우기 전의 4624 로그온 기록을 볼 방법이 있는가?',
 'Discover에서 62123(수준 12)을 보았다. 파일이 지워졌다고 보고해도 되는가?',
 '62154 경보가 하루에 수백 건이다. 누군가 Defender를 끈 것인가?'),
 h('확인 문제 해설'),ol(
 '1102(The audit log was cleared)이다. 기록 번호는 1로 돌아가지 않고 지우기 전 마지막 번호 다음부터 이어진다.',
 'System 로그의 104이다. Security가 아닌 로그를 지운 기록은 System에 남는다.',
 '1102의 ClientProcessId와 같은 ProcessId의 Sysmon 1을 찾는다. 이 장에서는 wevtutil.exe cl Security(25138)였다.',
 '있다. 7.2처럼 보존한 EVTX 사본이 있으면 그것을 읽는다. 없으면 Core archives에서 eventRecordID와 channel로 찾는다.',
 '안 된다. 62123은 탐지이다. 같은 detection ID의 62124(1117)에서 Action Name과 Error Code를 확인하고, Windows에서 파일이 없는지 본다.',
 '그렇다고 할 수 없다. 이 실습망에서는 MAPS 실패 시각 갱신이 5007을 계속 만든다. Message의 레지스트리 경로를 보고, 5001과 DisableRealtimeMonitoring을 따로 찾는다.'),
 h('더 읽을거리'),
 p('wevtutil의 epl · cl 명령과 옵션이다.'),
 link('Microsoft Learn · wevtutil','https://learn.microsoft.com/windows-server/administration/windows-commands/wevtutil'),
 p('Defender 이벤트 ID와 뜻의 목록이다.'),
 link('Microsoft Learn · Microsoft Defender Antivirus event IDs','https://learn.microsoft.com/defender-endpoint/troubleshoot-microsoft-defender-antivirus'),
 p('EICAR 시험 파일의 정의이다.'),
 link('EICAR · Anti Malware Testfile','https://www.eicar.org/download-anti-malware-testfile/'),
 p('이 장의 동작에 해당하는 MITRE ATT&CK 기법이다.'),
 link('MITRE ATT&CK · T1070.001 Clear Windows Event Logs','https://attack.mitre.org/techniques/T1070/001/'),
 link('MITRE ATT&CK · T1562.001 Disable or Modify Tools','https://attack.mitre.org/techniques/T1562/001/'))

b.section('7장 참고 자료',
 h('[1] xOC Range Core 릴리스'),
 p('이 장의 실측에 쓴 Core 릴리스이다. 7장을 위해 Core를 바꾸지 않았다.'),
 link('xOC Range Core 릴리스 · '+RELEASE,'https://github.com/mrgrit/hack_ir_release/releases'),
 h('[2] Wazuh 규칙'),
 p('63103 · 63104는 Windows 이벤트 로그 규칙, 62123 · 62124 · 62151 · 62152 · 62154는 Defender 규칙이다. siem 컨테이너의 /var/ossec/ruleset/rules/에서 규칙 ID로 찾는다.'))

if __name__=='__main__':
    b.save()
