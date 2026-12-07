"""REV02 chapter 4 (book 2): persistence with services, scheduled tasks and Run values. Every output quoted here was
measured on the xoc-core VM (192.168.0.37, release xocrange-core-20261206-36d6347, 2026-12-06). Measurements and
incidents are in editorial/rev02/chapter04-measure.md, the plan in chapter04-plan.md."""
from rev02_common import *
b=Chapter(4,'서비스와 작업을 이용한 지속화');c=b.command
fig=lambda name,cap:image(f'assets/figures/rev02/chapter04/{name}.png',cap)
from chapter04_screens import screen, ref
RELEASE='xocrange-core-20261206-36d6347'
WPS='Windows 실습 PC · 관리자 PowerShell';DISC='독자 PC · Discover';SIEM='siem 컨테이너 · 셸'
RUN='HKCU\\Software\\Microsoft\\Windows\\CurrentVersion\\Run'
MISSING='C:\\Windows\\Temp\\book2_ch04_missing.exe'

b.section('4장  서비스와 작업을 이용한 지속화',
 p('침입자는 PC가 다시 켜지거나 사용자가 다시 로그온해도 자기 프로그램이 실행되기를 바란다. 이것을 지속화라고 한다. Windows에서 흔한 자리는 서비스, 예약 작업, 레지스트리 Run 값 세 가지이다.'),
 p('이 장에서는 세 자리에 실습용 항목을 하나씩 등록한다. 등록할 때 남는 기록, 실제로 실행될 때 남는 기록, 지금 남아 있는 상태를 나눠서 본다. 세 가지는 서로 다른 사실이다. 등록 기록이 있다고 실행된 것은 아니다.'),
 h('학습 목표'),ul('서비스 등록 기록 7045와 4697에서 경로, 시작 방식, 실행 계정, 등록한 계정을 읽는다.','예약 작업 기록 4698의 작업 XML에서 실행 조건, 실행 계정, 실행할 명령을 읽고 실제 실행을 Sysmon 1로 확인한다.','Run 값 변경 기록(Sysmon 13)에서 값을 쓴 프로세스, 바뀐 위치, 저장된 명령을 구분한다.','등록 기록, 실행 기록, 현재 상태를 나눠 조사 메모를 쓰고 원상복구를 확인한다.'),
 fig('roadmap','도식 4-1. 4장 학습 순서.'),
 h('준비와 완료 기준'),
 table(['항목','내용'],[
 ['실행 위치','Windows 실습 PC의 관리자 PowerShell과 이벤트 뷰어, siem 컨테이너 셸, 독자 PC의 Discover'],
 ['선행 조건','3장을 마쳤다. Core가 '+RELEASE+' 이상이다.'],
 ['소요 시간','약 50분'],
 ['완료 기준','4.6의 원상복구 점검표를 모두 확인한다.'],
 ['결과가 다를 때','각 절의 "결과가 다를 때"와 부록 B를 따른다.']],[29,98]),
 box('field','이 장에서 등록하는 서비스와 Run 값은 없는 파일을 가리킨다. 서비스를 시작하거나 그 파일을 만들지 않는다. 예약 작업은 문구 하나를 출력하는 PowerShell만 실행한다.'),
 brk=True,level='chapter')

b.section('4.1  실습 전 기준값',
 p('1장 1.6과 같이 Windows 화면에서 관리자 PowerShell을 연다. 이 장의 명령은 모두 이 창 하나에서 실행한다. 4.2부터 쓰는 변수 $start가 이 창에 남아 있어야 한다.'),
 c('hostname\nwhoami.exe\nGet-Service WazuhSvc,Sysmon64,Schedule |\n  Format-Table Name,Status,StartType','컴퓨터 이름, 실행 계정, 이 장에서 쓰는 세 서비스의 상태를 확인한다.','Get-Service는 쉼표로 지정한 서비스의 상태를 출력한다. Schedule은 작업 스케줄러 서비스이다. 파이프(|)는 결과를 Format-Table에 넘겨 지정한 열만 표로 보인다.','OFFICE-WIN01, office-win01\\docker가 나오고 세 서비스가 Running, Automatic이다.',where=WPS),
 c("auditpol.exe /get /subcategory:'{0CCE9211-69AE-11D9-BED3-505054503030}',\n  '{0CCE9227-69AE-11D9-BED3-505054503030}'",'서비스 설치와 예약 작업 기록에 필요한 감사 하위 범주를 확인한다.','{0CCE9211-…}은 Security System Extension, {0CCE9227-…}은 Other Object Access Events의 GUID이다. 3장 C03-15처럼 GUID로 지정하면 표시 언어와 무관하다. 한 줄로 입력한다.','둘 다 No Auditing이다.',where=WPS),
 code('Category/Subcategory                      Setting\nSystem\n  Security System Extension               No Auditing\n\nObject Access\n  Other Object Access Events              No Auditing'),
 table(['감사 하위 범주','남기는 이벤트','이 PC의 기본값'],[
 ['Security System Extension','4697 서비스 설치','감사 안 함'],
 ['Other Object Access Events','4698 작업 생성 · 4699 작업 삭제','감사 안 함'],
 ['(감사 정책과 무관)','System 로그 7045 서비스 설치','항상 남음']],[44,48,35]),
 p('이 PC에서는 기본 상태로 4697과 4698이 남지 않는다. 7045는 System 로그에 서비스 제어 관리자가 남기므로 감사 정책과 관계없다. 이 장에서는 두 하위 범주의 성공 감사를 켜고, 4.6에서 다시 끈다.'),
 c("sc.exe query book2_ch04_svc\nschtasks.exe /query /tn book2_ch04_task\nreg.exe query "+RUN+"\nTest-Path "+MISSING,'이 장에서 쓸 이름과 경로가 비어 있는지 확인한다.','sc.exe query는 서비스 상태, schtasks.exe /query /tn은 예약 작업, reg.exe query는 레지스트리 키의 값을 출력한다. PowerShell에서는 sc가 다른 명령의 별칭이므로 sc.exe로 쓴다. Test-Path는 파일이 있으면 True를 출력한다.','서비스는 1060(없음), 작업은 ERROR: The system cannot find the file specified.이다. Run 키에는 OneDrive와 MicrosoftEdgeAutoLaunch_… 두 값만 있다. Test-Path는 False이다.',where=WPS),
 p('이미 같은 이름이 있으면 지우지 않는다. 그 항목의 내용을 사건 노트에 적고 다른 이름으로 진행한다.'),
 c("$start = Get-Date\nauditpol.exe /set /subcategory:'{0CCE9211-69AE-11D9-BED3-505054503030}' /success:enable\nauditpol.exe /set /subcategory:'{0CCE9227-69AE-11D9-BED3-505054503030}' /success:enable",'실습 시작 시각을 변수에 넣고 두 하위 범주의 성공 감사를 켠다.','$start에 현재 시각을 넣어 두면 이후 Get-WinEvent에서 이 시각 뒤의 기록만 고를 수 있다. /success:enable은 성공 감사만 켠다.','The command was successfully executed.가 두 번 나온다. C04-02를 다시 실행하면 둘 다 Success이다.',where=WPS),
 p('감사 정책을 바꿨으므로 3.7처럼 4719 두 건과 경보 60112(수준 8) 두 건이 남는다. 이 장의 실습이 만든 기록이다.'))

b.section('4.2  서비스 등록',
 p('서비스는 Windows가 사용자 로그온과 관계없이 실행하는 프로그램이다. 서비스 제어 관리자(Service Control Manager, SCM)가 등록, 시작, 중지를 맡는다. 등록 정보에는 실행 파일 경로, 시작 방식, 실행 계정이 들어간다. 시작 방식이 자동이면 PC가 켜질 때마다 실행된다.'),
 box('predict','없는 파일을 가리키는 서비스를 등록한다. 등록은 성공할까? 성공한다면 7045와 4697 중 무엇이 남고, 등록한 계정은 어디에 남을까?'),
 c('sc.exe create book2_ch04_svc binPath= '+MISSING+' start= demand','없는 파일을 가리키는 수동 시작 서비스를 등록한다.','create 뒤에 서비스 이름을 쓴다. binPath=는 실행 파일 경로, start= demand는 요청할 때만 시작하는 수동 시작이다. 등호 뒤에 공백 하나가 있어야 한다. 실행 계정을 지정하지 않으면 LocalSystem이다.','[SC] CreateService SUCCESS가 나온다. 파일이 없어도 등록은 성공한다.',where=WPS),
 c('sc.exe qc book2_ch04_svc\nsc.exe query book2_ch04_svc','저장된 구성과 현재 상태를 확인한다.','qc는 등록된 구성, query는 지금 상태를 출력한다.','아래와 같다.',where=WPS),
 code('SERVICE_NAME: book2_ch04_svc\n        TYPE               : 10  WIN32_OWN_PROCESS\n        START_TYPE         : 3   DEMAND_START\n        BINARY_PATH_NAME   : C:\\Windows\\Temp\\book2_ch04_missing.exe\n        SERVICE_START_NAME : LocalSystem\n...\n        STATE              : 1  STOPPED\n        WIN32_EXIT_CODE    : 1077  (0x435)'),
 p('SERVICE_START_NAME LocalSystem은 서비스가 시작되면 쓸 계정이다. 지금 실행 중이라는 뜻이 아니다. STATE는 STOPPED이고 WIN32_EXIT_CODE 1077은 등록 뒤 한 번도 시작한 적이 없다는 뜻이다. 서비스 등록은 관리자 권한이 있어야 한다. 이 실습은 이미 관리자인 Docker가 등록했다. 권한 상승이 일어난 것이 아니다.'),
 h('이벤트 뷰어에서 7045와 4697 읽기'),
 p('이벤트 뷰어에서 Windows Logs → System을 선택하고 Filter Current Log...의 Event IDs 칸에 7045를 입력한다. 방금 시각의 기록을 선택한다.'),
 screen('ev-7045','7045 · 서비스 설치(System 로그).'),
 table(['항목','값','읽는 법'],[
 ['Service Name','book2_ch04_svc','등록한 서비스 이름'],
 ['Service File Name','C:\\Windows\\Temp\\book2_ch04_missing.exe','실행할 파일. 등록 명령을 실행한 sc.exe가 아니다'],
 ['Service Start Type','demand start','수동 시작'],
 ['Service Account','LocalSystem','시작되면 쓸 계정'],
 ['User(아래 머리글)','OFFICE-WIN01\\Docker','이벤트를 일으킨 계정']],[34,46,47]),
 p('화면 왼쪽 Custom Views의 항목은 저자가 촬영을 위해 기록 한 건만 고른 보기이다. 독자는 필터 결과에서 같은 기록을 고른다.'),
 p('Windows Logs → Security로 옮겨 Event IDs에 4697을 입력한다. 같은 초의 기록이 있다.'),
 screen('ev-4697','4697 · 서비스 설치(Security 로그).'),
 table(['항목','값','읽는 법'],[
 ['Subject Account Name','Docker','서비스를 등록한 계정'],
 ['Subject Logon ID','0x38EB0','등록한 로그온 세션. 4698 · 4699에도 같은 값이 나온다'],
 ['Service Type','0x10','자기 프로세스로 실행되는 서비스'],
 ['Service Start Type','3','수동 시작(demand)'],
 ['Service Account','LocalSystem','시작되면 쓸 계정']],[34,30,63]),
 p('7045는 감사 정책과 관계없이 남지만 등록한 계정은 머리글 User에만 있다. 4697은 감사 정책이 켜져 있어야 남고, 등록한 계정과 Logon ID를 설명에 적는다. 3장의 4624와 Logon ID로 이으면 어느 로그온 세션이 등록했는지 알 수 있다.'),
 c("Get-WinEvent -FilterHashtable @{ LogName='System'; Id=7045; StartTime=$start } |\n  Format-Table TimeCreated,Id,RecordId -AutoSize\nGet-WinEvent -FilterHashtable @{ LogName='Security'; Id=4697; StartTime=$start } |\n  Format-Table TimeCreated,Id,RecordId -AutoSize",'두 기록의 시각과 기록 번호를 PowerShell로 확인한다.','LogName으로 채널을, StartTime=$start로 C04-04 뒤의 기록만 고른다. 기록 번호는 채널마다 따로 센다.','같은 초에 System 7045와 Security 4697이 하나씩 나온다. 책의 실행에서는 7045가 630, 4697이 2867이었다.',where=WPS),
 h('Discover에서 확인'),
 c('agent.name:"office-win01" and data.win.system.eventID:"7045"','서비스 설치 경보를 찾는다.','이벤트 ID 하나로 고른다.','규칙 61138(New Windows Service Created, 수준 5) 한 건이 나온다.',where=DISC,prefix='Q'),
 screen('discover-7045','7045 경보.'),
 screen('discover-7045-fields','7045 경보의 필드.',110),
 p('Wazuh의 필드 이름은 serviceName, imagePath, startType, accountName이다. imagePath의 역슬래시는 두 개씩 보인다. 1장에서 본 JSON 표기 때문이다.'),
 c('agent.name:"office-win01" and data.win.system.eventID:"4697"','4697 경보를 찾는다.','이벤트 ID 하나로 고른다.','No Results가 나온다.',where=DISC,prefix='Q'),
 screen('discover-4697','4697 검색 결과 없음.'),
 p('3.3의 4648과 같다. 4697과 일치하는 기본 규칙이 없어 경보가 되지 않았다. C01-02로 siem 컨테이너의 셸에 들어가 archives에서 찾는다. 기록 번호는 C04-07에서 본 값으로 바꾼다. 기록 번호는 채널마다 따로 세므로 이벤트 ID도 함께 고른다.'),
 c("grep -rh '\"eventRecordID\":\"2867\"' /var/ossec/logs/archives/ \\\n  | grep office-win01 | grep '\"eventID\":\"4697\"' \\\n  | head -n 1 | python3 -m json.tool\nexit",'Manager가 받은 4697 기록을 archives에서 찾는다.','3장 C03-08과 같은 형식이다. 줄 끝의 역슬래시(\\)는 다음 줄까지 한 명령이라는 뜻이다. 두 번째 grep으로 같은 번호의 다른 채널 기록을 뺀다.','eventdata에 아래 값이 있고 rule 항목이 없다.',where=SIEM),
 code('            "eventdata": {\n                "subjectUserName": "Docker",\n                "subjectLogonId": "0x38eb0",\n                "serviceName": "book2_ch04_svc",\n                "serviceFileName": "C:\\\\\\\\Windows\\\\\\\\Temp\\\\\\\\book2_ch04_missing.exe",\n                "serviceType": "0x10",\n                "serviceStartType": "3",\n                "serviceAccount": "LocalSystem",\n                "clientProcessId": "1768",\n                "parentProcessId": "8688"\n            }'),
 p('clientProcessId 1768은 서비스를 등록한 프로세스의 번호이다. 같은 초의 Sysmon 이벤트 1에서 ProcessId 1768을 찾으면 "C:\\WINDOWS\\system32\\sc.exe" create book2_ch04_svc … 명령 줄이 나온다. parentProcessId 8688은 그 부모인 관리자 PowerShell이다.'),
 table(['기록','채널 · 번호','Wazuh'],[
 ['7045 서비스 설치','System 630','61138 · 수준 5'],
 ['4697 서비스 설치','Security 2867','경보 없음 · archives에만'],
 ['Sysmon 1 sc.exe create','Sysmon 22464','경보 없음'],
 ['Sysmon 13 …\\Services\\book2_ch04_svc\\ImagePath','Sysmon 22469','92307 · 수준 3']],[56,32,39]),
 p('Sysmon은 서비스가 등록되면서 레지스트리 HKLM\\System\\CurrentControlSet\\Services 아래에 쓰인 값도 기록했다. 값을 쓴 프로세스는 services.exe이다. SCM이 sc.exe의 요청을 받아 썼기 때문이다.'),
 h('결과가 다를 때'),
 p('C04-05가 [SC] OpenSCManager FAILED 5이면 관리자 PowerShell이 아니다. 1073이면 같은 이름의 서비스가 있다. 4697이 없으면 C04-04의 감사 정책 설정을 C04-02로 확인한다.'))

b.section('4.3  예약 작업',
 p('예약 작업은 정해진 조건이 되면 작업 스케줄러가 실행하는 명령이다. 조건(트리거)은 시각, 로그온, 시작 등이다. 작업 하나는 이름, 트리거, 실행 계정, 실행할 명령과 인자로 이루어진다. 명령이 같아도 트리거와 계정이 다르면 다른 작업이다.'),
 p('로그온할 때 SYSTEM 계정으로 PowerShell을 실행하는 작업을 등록하고, 트리거를 기다리지 않고 한 번 실행한다. REV01은 매분 실행하는 작업을 썼다. 이 책은 실습이 끝난 뒤에도 반복 실행되지 않도록 로그온 트리거를 쓴다.'),
 c('schtasks.exe /create /tn book2_ch04_task /tr "powershell.exe -NoProfile -Command Write-Output book2-ch04-task" /sc ONLOGON /ru SYSTEM','로그온 때 SYSTEM으로 실행되는 작업을 등록한다.','/tn은 작업 이름, /tr은 실행할 명령 전체이다. 큰따옴표로 명령과 인자를 하나로 묶는다. -NoProfile은 개인 설정 스크립트를 읽지 않는 옵션이다. /sc ONLOGON은 로그온 트리거, /ru SYSTEM은 실행 계정이다. 한 줄로 입력한다.','SUCCESS: The scheduled task "book2_ch04_task" has successfully been created.가 나온다.',where=WPS),
 c('schtasks.exe /query /tn book2_ch04_task /xml','저장된 작업 정의를 XML로 본다.','/xml은 작업 정의 전체를 XML로 출력한다.','아래 부분을 찾는다.',where=WPS),
 code('<RegistrationInfo>\n  <Author>OFFICE-WIN01\\Docker</Author>\n  <URI>\\book2_ch04_task</URI>\n</RegistrationInfo>\n<Principals>\n  <Principal id="Author">\n    <UserId>S-1-5-18</UserId>\n  </Principal>\n</Principals>\n<Triggers>\n  <LogonTrigger>\n    <StartBoundary>2026-12-06T22:53:00</StartBoundary>\n  </LogonTrigger>\n</Triggers>\n<Actions Context="Author">\n  <Exec>\n    <Command>powershell.exe</Command>\n    <Arguments>-NoProfile -Command Write-Output book2-ch04-task</Arguments>\n  </Exec>\n</Actions>'),
 table(['XML 요소','값','읽는 법'],[
 ['Author','OFFICE-WIN01\\Docker','작업을 등록한 계정. 실행 계정이 아니다'],
 ['UserId','S-1-5-18','실행 계정. LocalSystem의 SID'],
 ['LogonTrigger','StartBoundary 이후 로그온','언제 실행되는가'],
 ['Command · Arguments','powershell.exe · -NoProfile …','무엇을 실행하는가']],[34,44,49]),
 c('schtasks.exe /run /tn book2_ch04_task\nGet-ScheduledTaskInfo -TaskName book2_ch04_task |\n  Format-List LastRunTime,LastTaskResult','작업을 한 번 실행하고 결과 값을 확인한다.','/run은 트리거를 기다리지 않고 바로 실행한다. Get-ScheduledTaskInfo는 마지막 실행 시각과 결과를 출력한다. 10초쯤 뒤에 두 번째 줄부터 다시 실행한다.','처음에는 LastTaskResult가 267009, 다시 보면 0이다.',where=WPS),
 p('267009는 16진수 0x41301로 "작업이 실행 중"이라는 뜻이다. 0은 정상 종료이다. 작업은 SYSTEM 계정의 세션 0에서 실행되었으므로 Write-Output의 문구는 관리자 PowerShell 창에 보이지 않는다. 창에 아무것도 없다고 실행되지 않은 것이 아니다.'),
 h('이벤트 뷰어에서 4698과 실행 기록 읽기'),
 p('Security 필터의 Event IDs를 4698로 바꾼다.'),
 screen('ev-4698','4698 · 예약 작업 생성.'),
 table(['항목','값','읽는 법'],[
 ['Subject Account Name · Logon ID','Docker · 0x38EB0','작업을 등록한 계정과 세션. 4697과 같은 세션'],
 ['Task Name','\\book2_ch04_task','작업 스케줄러 안의 경로와 이름'],
 ['Task Content','작업 XML 전체','C04-10과 같은 내용. RunLevel LeastPrivilege가 더 있다'],
 ['ClientProcessId','6400','등록한 schtasks.exe의 프로세스 번호']],[42,34,51]),
 p('4698은 작업이 만들어졌다는 기록이다. C04-11의 실행은 4698에 남지 않는다. 실행은 Sysmon 이벤트 1로 확인한다. Applications and Services Logs → Microsoft → Windows → Sysmon → Operational을 선택하고 Event IDs에 1을 입력한다. C04-11 시각의 powershell.exe를 찾는다.'),
 screen('ev-sysmon1-task','Sysmon 1 · 작업이 실행한 PowerShell.'),
 table(['항목','값','읽는 법'],[
 ['Image','…\\WindowsPowerShell\\v1.0\\powershell.exe','실행된 프로그램'],
 ['CommandLine','"powershell.exe" -NoProfile -Command Write-Output book2-ch04-task','작업 XML의 Command와 Arguments'],
 ['User','NT AUTHORITY\\SYSTEM','작업 XML의 UserId'],
 ['ParentCommandLine','svchost.exe -k netsvcs -p -s Schedule','작업 스케줄러 서비스가 실행했다']],[32,55,40]),
 c("Get-WinEvent -FilterHashtable @{ LogName='Security'; Id=4698; StartTime=$start } |\n  Format-Table TimeCreated,Id,RecordId -AutoSize",'4698의 기록 번호를 확인한다.','C04-07과 같은 형식이다.','한 줄이 나온다. 책의 실행에서는 2868이었다.',where=WPS),
 h('Discover에서 확인'),
 c('agent.name:"office-win01" and data.win.system.eventID:"4698"','예약 작업 생성 경보를 찾는다.','이벤트 ID 하나로 고른다.','규칙 60228(A scheduled task was created, 수준 4) 한 건이 나온다.',where=DISC,prefix='Q'),
 screen('discover-4698','4698 경보.'),
 screen('discover-4698-fields','4698 경보의 필드.',110),
 p('경보 문서에는 taskContent 필드에 작업 XML 전체가 들어 있다. 문서를 펼쳐 taskContent를 끝까지 읽는다. &lt; 같은 표기는 꺾쇠(<)를 바꿔 쓴 것이다.'),
 p('같은 시각에 수준 9 경보가 하나 더 났다.'),
 c('agent.name:"office-win01" and rule.id:"92205"','수준 9 경보 92205를 찾는다.','규칙 ID 하나로 고른다.','최근 24시간에 여러 건이 나온다. C04-11 시각의 한 건을 펼친다.',where=DISC,prefix='Q'),
 screen('discover-92205-fields','C04-11 직후의 92205 · SYSTEM PowerShell이 만든 임시 스크립트.',110),
 p('92205(Powershell process created an executable file in Windows root folder)는 3.5의 92213과 원인이 같다. PowerShell은 시작할 때 실행 정책을 확인하려고 임시 스크립트 __PSScriptPolicyTest_*.ps1을 만든다. SYSTEM 계정의 임시 폴더는 C:\\Windows\\SystemTemp이므로 "Windows 폴더"에 파일을 만든 규칙에 걸렸다. 책의 실행에서 이 PC의 92205는 24시간에 30건이었고 모두 같은 형태였다.'),
 p('작업이 실행한 PowerShell이 무엇을 했는지는 이 경보로 알 수 없다. 같은 프로세스의 Sysmon 1 CommandLine을 본다. 이번에는 Write-Output 하나였다.'),
 h('결과가 다를 때'),
 p('C04-09가 ERROR: Access is denied.이면 관리자 PowerShell이 아니다. 4698이 없으면 Other Object Access Events 감사를 C04-02로 확인한다. LastTaskResult가 계속 267009이면 몇 초 뒤 다시 본다.'))

b.section('4.4  Run 값',
 p('레지스트리는 Windows와 프로그램의 설정 저장소이다. 키는 폴더, 값은 그 안의 항목, 데이터는 값에 저장된 내용이다. HKCU는 지금 PowerShell을 실행한 계정의 HKEY_CURRENT_USER이다.'),
 p(RUN+' 아래의 값은 그 사용자가 로그온할 때 실행할 명령이다. 이 PC에도 OneDrive와 Edge가 이 자리에 있다(C04-03). 정상 프로그램이 쓰는 자리이므로 침입자의 프로그램도 섞여 들어가기 쉽다.'),
 c('reg.exe add '+RUN+' /v book2_ch04_run /t REG_SZ /d '+MISSING,'Run 키에 없는 파일을 가리키는 값을 추가한다.','add는 값 추가, /v는 값 이름, /t REG_SZ는 문자열 형식, /d는 저장할 데이터이다. /f를 쓰지 않으므로 같은 이름의 값이 있으면 덮어쓸지 묻는다. 한 줄로 입력한다.','The operation completed successfully.가 나온다.',where=WPS),
 c('reg.exe query '+RUN+' /v book2_ch04_run','추가한 값을 다시 읽는다.','/v로 값 하나만 출력한다.','book2_ch04_run    REG_SZ    C:\\Windows\\Temp\\book2_ch04_missing.exe가 나온다.',where=WPS),
 p('이 값은 Docker가 다음에 로그온할 때 실행된다. 이 실습에서는 로그오프하지 않으므로 실행되지 않는다. 파일도 없다.'),
 h('이벤트 뷰어에서 Sysmon 13 읽기'),
 p('Sysmon Operational의 필터에서 Event IDs를 13으로 바꾼다. C04-13 시각의 기록을 선택한다.'),
 screen('ev-sysmon13-run','Sysmon 13 · Run 값 설정.'),
 table(['항목','값','읽는 법'],[
 ['EventType','SetValue','값을 썼다'],
 ['Image','C:\\WINDOWS\\system32\\reg.exe','값을 쓴 프로세스'],
 ['TargetObject','HKU\\S-1-5-21-…-1000\\…\\Run\\book2_ch04_run','바뀐 위치. HKCU 대신 사용자 SID로 적힌다'],
 ['Details','C:\\Windows\\Temp\\book2_ch04_missing.exe','저장된 데이터. 로그온 때 실행할 명령'],
 ['User','OFFICE-WIN01\\Docker','reg.exe를 실행한 계정']],[26,52,49]),
 fig('registry','도식 4-2. Sysmon 13의 세 필드.'),
 p('HKCU로 입력했지만 기록에는 HKU\\<사용자 SID>로 남는다. 다른 위치가 아니다. SID 끝의 1000은 Docker의 RID이다. 다른 사용자의 Run 키였다면 다른 SID가 나온다. Details에 파일 경로가 있어도 그 파일이 실행되었다는 뜻은 아니다.'),
 c("Get-WinEvent -FilterHashtable @{ LogName='Microsoft-Windows-Sysmon/Operational';\n  Id=13; StartTime=$start } | Where-Object Message -like '*book2_ch04_run*' |\n  Format-List TimeCreated,RecordId,Message",'Run 값 설정 기록을 PowerShell로 찾는다.','Where-Object Message -like는 메시지에 지정한 글자가 있는 기록만 남긴다. 별표(*)는 앞뒤의 다른 글자를 허용한다.','한 건이 나온다. 책의 실행에서는 22502였다.',where=WPS),
 h('Discover에서 확인'),
 c('agent.name:"office-win01" and rule.id:("92302" or "92041")','Run 값 추가 때 난 경보 두 가지를 찾는다.','괄호 안의 or로 규칙 ID 두 개를 고른다.','같은 초에 두 건이 나온다. 92302(수준 6)와 92041(수준 10)이다.',where=DISC,prefix='Q'),
 screen('discover-run','Run 값 추가 때의 두 경보.'),
 screen('discover-92302-fields','92302 · Sysmon 13의 필드.',110),
 screen('discover-92041-fields','92041 · Sysmon 1의 필드.',110),
 table(['규칙','수준','원본','설명'],[
 ['92302','6','Sysmon 13 · 22502','reg.exe로 다음 로그온 때 실행할 값을 바꿨다'],
 ['92041','10','Sysmon 1 · 22500','레지스트리에 Base64 같은 값을 넣었다']],[18,14,34,61]),
 p('92041이 더 높다. 그런데 넣은 값은 평범한 파일 경로이다. 규칙은 reg.exe add 명령 줄의 글자 모양만 보고 Base64 같다고 판단했다. 92302는 무엇을 했는지 정확히 설명하지만 수준은 6이다. 3.5와 같이 수준보다 필드를 본다.'),
 p('Sysmon 13의 ProcessGuid는 값을 쓴 reg.exe의 것이다. 같은 ProcessGuid의 Sysmon 1을 찾으면 부모 프로세스와 전체 명령 줄이 나온다. 이번에는 부모가 관리자 PowerShell이었다. 등록된 book2_ch04_missing.exe의 실행 기록은 아니다.'),
 h('결과가 다를 때'),
 p('Sysmon 13이 없으면 Sysmon 설정의 RegistryEvent 조건을 확인한다. 이 PC의 설정(C:\\OEM\\sysmon.xml)은 TargetObject에 \\CurrentVersion\\Run이 들어 있으면 기록한다.'))

b.section('4.5  현재 상태 확인',
 p('이벤트는 바뀐 순간의 기록이다. 지금 그 항목이 남아 있는지는 따로 조회해야 한다. 등록 뒤에 누가 지웠거나 바꿨을 수 있다.'),
 p('REV01은 osquery로 현재 상태를 조회했다. osquery는 운영체제 정보를 SQL 표처럼 읽는 도구이다. Core의 Windows 실습 PC에는 osquery가 설치되어 있지 않다.'),
 c("Test-Path 'C:\\Program Files\\osquery'\nSelect-String -Path 'C:\\Program Files (x86)\\ossec-agent\\ossec.log' `\n  -SimpleMatch 'osquery' | Select-Object -Last 1","osquery 설치 여부와 Wazuh 에이전트의 osquery 모듈 상태를 확인한다.","Select-String -SimpleMatch는 글자 그대로 찾는다. 에이전트 로그에서 osquery가 들어간 마지막 줄을 본다. 줄 끝의 백틱(`)은 다음 줄까지 한 명령이라는 뜻이다.","False와 wazuh-modulesd:osquery: INFO: Module disabled. Exiting...이 나온다.",where=WPS),
 p('에이전트 설정에는 osquery 모듈 항목이 있지만 disabled이고, 실행 파일도 없다. 그래서 Discover에 osquery 결과가 오지 않는다. 이 장에서는 PowerShell로 현재 상태를 조회한다.'),
 c("Get-CimInstance Win32_Service -Filter \"Name='book2_ch04_svc'\" |\n  Format-List Name,PathName,StartMode,StartName,State",'서비스의 현재 구성과 상태를 조회한다.','Get-CimInstance는 WMI 클래스의 객체를 읽는다. Win32_Service는 서비스 목록이다. -Filter의 조건은 WMI 질의 문법이며 값은 작은따옴표로 묶는다.','PathName 경로, StartMode Manual, StartName LocalSystem, State Stopped이다.',where=WPS),
 c("Get-ScheduledTask -TaskName book2_ch04_task |\n  Format-List TaskName,State,@{n='Execute';e={$_.Actions.Execute}},\n  @{n='UserId';e={$_.Principal.UserId}}",'예약 작업의 현재 상태, 실행할 프로그램, 실행 계정을 조회한다.','@{n=…;e={…}}는 계산 속성이다. n은 열 이름, e는 값을 만드는 식이다. $_는 지금 처리하는 작업 객체이다.','State Ready, Execute powershell.exe, UserId SYSTEM이다.',where=WPS),
 c("Get-ItemProperty "+RUN.replace('HKCU\\','HKCU:\\')+" |\n  Format-List book2_ch04_run",'Run 값의 현재 데이터를 조회한다.','Get-ItemProperty는 레지스트리 키의 값을 읽는다. PowerShell에서는 HKCU 뒤에 콜론(:)을 붙인다.','book2_ch04_run : C:\\Windows\\Temp\\book2_ch04_missing.exe가 나온다.',where=WPS),
 fig('layers','도식 4-3. 세 항목의 등록 기록, 실행 기록, 현재 상태.'),
 p('도식 4-3은 이 장에서 본 기록을 한 표로 모은 것이다. 서비스는 등록만 되었고 실행 기록이 없다. 예약 작업은 등록과 실행이 모두 있다. Run 값은 등록만 있고 실행은 다음 로그온 때이다. 조사 메모에는 세 열을 따로 쓴다.'),
 h('이번 실습의 경보 한눈에 보기'),
 p('Discover의 시간 범위를 실습한 10분으로 좁히고 이 장의 규칙 여섯 개를 한 번에 찾는다. 시간 범위는 오른쪽 위 날짜를 눌러 Absolute로 바꾼다.'),
 c('agent.name:"office-win01" and rule.id:("61138" or "92307"\n  or "60228" or "92205" or "92302" or "92041")','이 장의 실습이 만든 경보를 모두 본다.','괄호 안의 or로 규칙 ID 여섯 개를 고른다.','여섯 건이 나온다. 24시간 범위로 두면 92205가 섞여 수십 건이 된다.',where=DISC,prefix='Q'),
 screen('discover-ch4-alerts','4장 실습의 경보 여섯 건(시간 범위 22:50~23:00).'),
 table(['동작','경보가 된 기록','경보가 없는 기록'],[
 ['서비스 등록','7045 → 61138(5) · Sysmon 13 ImagePath → 92307(3)','4697 · Sysmon 1 sc.exe'],
 ['예약 작업 등록 · 실행','4698 → 60228(4) · Sysmon 11 → 92205(9)','Sysmon 1 schtasks.exe · powershell.exe'],
 ['Run 값 추가','Sysmon 13 → 92302(6) · Sysmon 1 → 92041(10)','Sysmon 12 CreateKey']],[30,56,41]),
 box('blind','상태 조회는 조회한 순간만 본다. 두 조회 사이에 만들어졌다 지워진 항목은 보이지 않는다. 반대로 이벤트만 보면 지금 남아 있는지 알 수 없다. 둘을 함께 쓴다.'))

b.section('4.6  원상복구',
 p('이 장에서 만든 서비스, 예약 작업, Run 값을 지우고 감사 정책을 4.1의 값으로 되돌린다. 지우기 전에 대상이 이 장에서 만든 그대로인지 다시 확인한다. 이벤트 로그는 지우지 않는다.'),
 c('sc.exe qc book2_ch04_svc\nschtasks.exe /query /tn book2_ch04_task /fo LIST\nreg.exe query '+RUN+' /v book2_ch04_run','지울 대상 세 개를 다시 확인한다.','/fo LIST는 목록 형식으로 출력한다.','서비스 경로가 C04-06과 같고, 작업이 Ready이고, Run 값의 데이터가 C04-14와 같다. 다르면 지우지 말고 바뀐 원인부터 조사한다.',where=WPS),
 c('sc.exe delete book2_ch04_svc\nschtasks.exe /delete /tn book2_ch04_task /f\nreg.exe delete '+RUN+' /v book2_ch04_run /f','서비스, 작업, Run 값을 지운다.','/f는 확인 질문 없이 지운다. reg.exe delete에 /v를 꼭 넣는다. 빠뜨리면 Run 키 전체를 지운다.','[SC] DeleteService SUCCESS, SUCCESS: The scheduled task "book2_ch04_task" was successfully deleted., The operation completed successfully.가 차례로 나온다.',where=WPS),
 c('sc.exe query book2_ch04_svc\nschtasks.exe /query /tn book2_ch04_task\nreg.exe query '+RUN+' /v book2_ch04_run','세 항목이 없는지 확인한다.','C04-03과 같은 조회이다.','서비스는 1060, 작업은 ERROR: The system cannot find the file specified., 값은 ERROR: The system was unable to find the specified registry key or value.이다.',where=WPS),
 c("Get-WinEvent -FilterHashtable @{ LogName='Security'; Id=4699; StartTime=$start } |\n  Format-Table TimeCreated,Id,RecordId -AutoSize\nGet-WinEvent -FilterHashtable @{ LogName='Microsoft-Windows-Sysmon/Operational';\n  Id=12; StartTime=$start } | Where-Object Message -like '*book2_ch04*' |\n  Format-Table TimeCreated,Id,RecordId -AutoSize",'삭제가 남긴 기록을 확인한다.','4699는 예약 작업 삭제이다. Sysmon 12는 레지스트리 키나 값의 생성 · 삭제이다.','4699 한 건과 Sysmon 12 여러 건이 나온다. 아래 표와 같다.',where=WPS),
 table(['기록','내용','Wazuh'],[
 ['Security 4699','\\book2_ch04_task 삭제 · Docker 0x38EB0','경보 없음 · archives에만'],
 ['Sysmon 12 DeleteKey','services.exe · …\\Services\\book2_ch04_svc','경보 없음'],
 ['Sysmon 12 DeleteKey','svchost.exe · …\\TaskCache\\Tree\\book2_ch04_task','경보 없음'],
 ['Sysmon 12 DeleteValue','reg.exe · …\\Run\\book2_ch04_run','경보 없음']],[34,57,36]),
 p('서비스 삭제는 System과 Security 로그에 기록을 남기지 않았다. Sysmon 12의 DeleteKey가 유일한 근거이다. 삭제는 등록보다 기록이 적다. 침입자가 흔적을 지운 뒤라면 등록 기록과 지금 없다는 사실을 함께 적는다.'),
 c("auditpol.exe /set /subcategory:'{0CCE9211-69AE-11D9-BED3-505054503030}' /success:disable\nauditpol.exe /set /subcategory:'{0CCE9227-69AE-11D9-BED3-505054503030}' /success:disable",'C04-04에서 켠 성공 감사를 끈다.','/success:disable은 성공 감사를 끈다.','The command was successfully executed.가 두 번 나온다. 4719 두 건과 60112 경보 두 건이 남는다.',where=WPS),
 c("auditpol.exe /get /subcategory:'{0CCE9211-69AE-11D9-BED3-505054503030}',\n  '{0CCE9227-69AE-11D9-BED3-505054503030}'\nGet-Service WazuhSvc,Sysmon64 | Format-Table Name,Status\nGet-MpComputerStatus | Format-List RealTimeProtectionEnabled,IsTamperProtected",'감사 정책, 센서, Defender가 기준값과 같은지 확인한다.','첫 명령은 C04-02와 같다. Get-MpComputerStatus는 Defender의 상태를 출력한다.','두 하위 범주가 No Auditing, 두 서비스가 Running, Defender 두 값이 True이다.',where=WPS),
 table(['점검 항목','확인'],[
 ['book2_ch04_svc 서비스 없음(1060)',''],
 ['book2_ch04_task 작업 없음',''],
 ['Run 값 book2_ch04_run 없음 · OneDrive · Edge 값은 그대로',''],
 ['감사 정책 두 하위 범주 = No Auditing',''],
 ['WazuhSvc · Sysmon64 Running',''],
 ['Defender 실시간 보호 · 변조 방지 True','']],[90,37]))

b.section('4장 정리',
 h('핵심 정리'),ul(
 '서비스 등록은 System 7045와 Security 4697로 남는다. 7045는 항상 남고 61138(수준 5) 경보가 된다. 4697은 감사 정책이 켜져 있어야 남고, 등록한 계정과 Logon ID가 있지만 경보가 되지 않는다.',
 '7045의 Service Account와 4698의 UserId는 실행할 계정이다. 등록한 계정은 4697 · 4698의 Subject에 있다.',
 '예약 작업은 4698의 작업 XML에서 트리거, 실행 계정, 명령을 함께 읽는다. 실행은 4698이 아니라 Sysmon 1(부모 Schedule 서비스)로 확인한다.',
 'Run 값의 Sysmon 13은 누가(Image) 어디에(TargetObject) 무엇을(Details) 썼는지 보여 준다. Details의 프로그램이 실행되었다는 뜻이 아니다.',
 '92205(수준 9)와 92041(수준 10)은 실습의 정상 동작에도 났다. 수준이 아니라 필드로 판단한다.',
 '등록 기록, 실행 기록, 현재 상태는 다른 사실이다. Core의 실습 PC에는 osquery가 없으므로 현재 상태는 PowerShell로 조회한다.'),
 h('확인 문제'),ol(
 '7045의 Service Account가 LocalSystem이다. 이 서비스가 SYSTEM 권한으로 실행되었다고 할 수 있는가?',
 'Discover에서 4697이 검색되지 않는다. 이 PC에서 서비스 등록이 없었다고 할 수 있는가?',
 '4698의 작업 XML에서 Author가 Docker, UserId가 S-1-5-18이다. 작업은 어느 계정으로 실행되는가?',
 'Sysmon 13의 Image가 reg.exe이고 Details가 C:\\Users\\Public\\a.exe이다. a.exe가 실행되었는가?',
 '92041(수준 10)이 92302(수준 6)보다 높다. 어느 경보가 이번 동작을 더 정확히 설명하는가?',
 '서비스를 지운 뒤 Security와 System 로그에 아무 기록이 없다. 삭제를 무엇으로 확인하는가?'),
 h('확인 문제 해설'),ol(
 '할 수 없다. LocalSystem은 시작될 때 쓸 계정이다. 이번 서비스는 STOPPED, 1077(시작한 적 없음)이었다. 실행은 서비스 시작 기록과 Sysmon 1로 확인한다.',
 '할 수 없다. 4697은 기본 규칙이 없어 경보가 되지 않는다. archives에서 찾고, 7045와 61138도 본다. 감사 정책이 꺼져 있으면 4697은 Windows에도 남지 않는다.',
 'S-1-5-18, 즉 SYSTEM으로 실행된다. Author는 등록한 계정이다.',
 '알 수 없다. Sysmon 13은 값을 쓴 기록이다. a.exe의 실행은 그 사용자의 다음 로그온 뒤 Sysmon 1에서 Image가 a.exe인 기록으로 확인한다.',
 '92302이다. reg.exe로 다음 로그온 때 실행할 값을 바꿨다는 설명이 동작과 맞다. 92041은 명령 줄의 글자 모양으로 판단한 오탐이었다.',
 'Sysmon 12 DeleteKey(services.exe, …\\Services\\<이름>)와 sc.exe query의 1060으로 확인한다.'),
 h('더 읽을거리'),
 p('4697과 4698 필드 설명이다. Subject와 서비스 · 작업의 실행 계정을 구분한다.'),
 link('Microsoft Learn · 4697(S): A service was installed in the system','https://learn.microsoft.com/previous-versions/windows/it-pro/windows-10/security/threat-protection/auditing/event-4697'),
 link('Microsoft Learn · 4698(S): A scheduled task was created','https://learn.microsoft.com/previous-versions/windows/it-pro/windows-10/security/threat-protection/auditing/event-4698'),
 p('sc.exe create의 옵션이다. binPath=와 start=의 값 앞 공백 규칙을 확인한다.'),
 link('Microsoft Learn · sc.exe create','https://learn.microsoft.com/windows-server/administration/windows-commands/sc-create'),
 p('Sysmon 이벤트 12 · 13의 필드 설명이다.'),
 link('Microsoft Learn · Sysmon','https://learn.microsoft.com/sysinternals/downloads/sysmon'))

b.section('4장 참고 자료',
 h('[1] xOC Range Core 릴리스'),
 p('이 장의 실측에 쓴 Core 릴리스이다. 4장을 위해 Core를 바꾸지 않았다.'),
 link('xOC Range Core 릴리스 · '+RELEASE,'https://github.com/mrgrit/hack_ir_release/releases'),
 h('[2] schtasks'),
 link('Microsoft Learn · schtasks','https://learn.microsoft.com/windows-server/administration/windows-commands/schtasks'))

if __name__=='__main__':
    b.save()
