"""REV02 chapter 2 (book 2): logon failures and remote logon. Every output quoted here was measured on
the xoc-core VM (192.168.0.37, release xocrange-core-20261206-dcfb9f6, 2026-12-06). Measurements and
incidents are in editorial/rev02/chapter02-measure.md, the plan in chapter02-plan.md."""
from rev02_common import *
b=Chapter(2,'로그온 실패와 원격 접속');c=b.command
fig=lambda name,cap:image(f'assets/figures/rev02/chapter02/{name}.png',cap)
from chapter02_screens import screen, ref
RELEASE='xocrange-core-20261206-dcfb9f6'
ATK='공격 단말 · student 셸';WPS='Windows 실습 PC · 관리자 PowerShell';DISC='독자 PC · Discover'

b.section('2장  로그온 실패와 원격 접속',
 p('이 장에서는 Windows 실습 PC에 원격 데스크톱(RDP) 로그온을 시도한다. 틀린 암호, 없는 계정, 계정 잠금, 원격 로그온 성공을 차례로 만들고, 각각이 남긴 Security 이벤트와 Wazuh 경보를 읽는다.'),
 p('공격 단말은 외부망에 있고 Windows 실습 PC는 업무망에 있다. 방화벽은 외부망에서 Windows의 3389번 포트로 가는 연결을 넘기지 않는다. 그래서 1권에서 장악한 업무용 PC office-pc01을 거쳐 들어간다. 이 경로 때문에 Windows 기록의 출발지 주소는 공격 단말이 아니라 office-pc01이 된다.'),
 h('학습 목표'),ul('SSH 로컬 포트 포워딩으로 업무망의 RDP 포트에 접근하는 경로를 설명한다.','4625의 Status·SubStatus로 암호 오류와 없는 계정을 구분하고, 4740으로 계정 잠금을 확인한다.','4624 로그온 유형 10과 같은 LogonId의 4634로 원격 대화형 세션의 시작과 끝을 확인한다.','출발지 주소(IpAddress)와 클라이언트 이름(WorkstationName)을 office-pc01의 SSH 기록과 이어 실제 공격 위치를 찾는다.'),
 fig('roadmap','도식 2-1. 2장 학습 순서.'),
 h('준비와 완료 기준'),
 table(['항목','내용'],[
 ['실행 위치','Windows 실습 PC의 관리자 PowerShell, 웹 터미널의 공격 단말, 독자 PC의 Discover'],
 ['선행 조건','1장을 마쳤다. Core가 '+RELEASE+' 이상이다(공격 단말에 xfreerdp3가 있다). office-pc01 student 암호를 안다.'],
 ['소요 시간','약 60분'],
 ['완료 기준','2.8의 시간표를 채우고 2.9의 원상복구 점검표를 모두 확인한다.'],
 ['결과가 다를 때','각 절의 "결과가 다를 때"와 부록 B를 따른다.']],[29,98]),
 box('field','이 장의 암호 대입은 독자가 만든 실습 계정과 실습망에만 한다. 같은 명령을 허가받지 않은 시스템에 쓰면 불법이다.'),
 brk=True,level='chapter')

b.section('2.1  실습 경로와 조사 위치',
 p('공격 단말(10.20.30.202)의 기본 경로는 방화벽(10.20.30.1)이다. 방화벽은 외부망에서 업무망으로 가는 연결 가운데 2222번을 office-pc01의 22번(SSH)으로 넘기는 것만 허용한다. Windows 실습 PC(10.20.70.10)의 3389번으로 가는 규칙은 없다.'),
 p('office-pc01과 Windows 실습 PC는 같은 업무망에 있다. office-pc01에서는 3389번에 바로 닿는다. 그래서 공격 단말에서 office-pc01로 SSH 연결을 열고, 그 연결 안으로 RDP를 보낸다. 이 방법을 SSH 로컬 포트 포워딩이라고 한다.'),
 fig('tunnel','도식 2-2. 공격 단말에서 Windows 실습 PC의 RDP 포트로 가는 경로.'),
 table(['구간','출발지','목적지','남는 기록'],[
 ['공격 단말 → 방화벽','10.20.30.202','10.20.30.1:2222','방화벽 수락 기록, IPS 검사'],
 ['방화벽 → office-pc01','10.20.30.202','10.20.70.21:22','office-pc01 auth.log, 경보 5715'],
 ['office-pc01 → Windows','10.20.70.21','10.20.70.10:3389','Windows Security 4625·4624·4740']],[34,24,30,39]),
 p('Windows는 TCP 연결을 맺은 상대, 즉 터널 출구인 office-pc01의 주소를 기록한다. 공격 단말의 주소는 office-pc01의 SSH 기록에 남는다. 이 장의 마지막에서 두 기록을 시각으로 잇는다.'),
 box('predict','Windows 4625의 IpAddress에는 어느 주소가 남을까? 10.20.30.202, 10.20.70.21, 127.0.0.1 가운데 하나를 고르고 이유를 적는다.'))

b.section('2.2  실습 계정과 잠금 정책 준비',
 p('Windows 실습 PC에는 RDP로 로그온할 일반 계정이 없다. 실습 계정 victim을 만들고 Remote Desktop Users 그룹에 넣는다. 계정 잠금 정책은 기본값이 10회·10분이다. 실습 시간을 줄이려고 5회·1분으로 바꾸고, 2.9에서 원래 값으로 원상복구한다.'),
 p('1장 1.6과 같이 Core 화면에서 Windows 화면을 열고 관리자 PowerShell을 실행한다. 먼저 현재 값을 기록한다.'),
 c('net.exe accounts\nauditpol.exe /get /subcategory:"Logon","Account Lockout"','잠금 정책과 로그온 감사 정책의 현재 값을 기록한다.','net.exe accounts는 로컬 계정 정책(암호·잠금)을 출력한다. auditpol.exe /get /subcategory는 지정한 감사 하위 범주의 설정을 출력한다.','Lockout threshold 10, duration 10, window 10. Logon은 Success and Failure, Account Lockout은 Success이다. 이 값을 사건 노트에 적는다.',where=WPS),
 code('Lockout threshold:                                    10\nLockout duration (minutes):                           10\nLockout observation window (minutes):                 10\n\nCategory/Subcategory                      Setting\nLogon/Logoff\n  Account Lockout                         Success\n  Logon                                   Success and Failure'),
 p('Logon 실패 감사가 꺼져 있으면 4625가 남지 않는다. Account Lockout 성공 감사가 꺼져 있으면 4740이 남지 않는다. 두 값이 다르면 실습을 진행하기 전에 auditpol.exe /set으로 켠다.'),
 c('$pw = Read-Host -Prompt "victim password" -AsSecureString\nNew-LocalUser -Name victim -Password $pw `\n  -Description "Book 2 chapter 2 practice account"\nAdd-LocalGroupMember -SID S-1-5-32-555 -Member victim\nGet-LocalGroupMember -SID S-1-5-32-555','실습 계정 victim을 만들고 원격 데스크톱 사용 권한을 준다.','Read-Host -AsSecureString은 입력한 문자를 화면에 표시하지 않고 보안 문자열로 받는다. New-LocalUser는 로컬 계정을 만든다. S-1-5-32-555는 Remote Desktop Users 그룹의 SID이다. 그룹 이름은 Windows 표시 언어에 따라 다르므로 SID로 지정한다.','victim password: 프롬프트에 실습 암호를 입력한다. 이 책은 victim-2026을 예로 쓴다. 마지막 줄에 OFFICE-WIN01\\victim이 나온다.',where=WPS),
 code('Name   Enabled Description\n----   ------- -----------\nvictim True    Book 2 chapter 2 practice account\n\nObjectClass Name                PrincipalSource\n----------- ----                ---------------\nUser        OFFICE-WIN01\\victim Local'),
 c('net.exe accounts /lockoutduration:1\nnet.exe accounts /lockoutwindow:1\nnet.exe accounts /lockoutthreshold:5\nnet.exe accounts','계정 잠금 정책을 5회·1분·1분으로 바꾼다.','lockoutthreshold는 잠금까지 허용하는 실패 횟수, lockoutduration은 잠금 유지 시간(분), lockoutwindow는 실패 횟수를 세는 관찰 기간(분)이다. 관찰 기간은 잠금 기간보다 길 수 없다. 그래서 줄일 때는 관찰 기간을 먼저, 늘릴 때는 잠금 기간을 먼저 바꾼다. 여기서는 둘 다 1로 같아서 순서와 무관하다.','각 줄이 The command completed successfully.를 출력한다. 마지막 출력에서 Lockout threshold 5, duration 1, window 1을 확인한다.',where=WPS),
 p('계정을 만들고 그룹을 바꾼 기록은 Wazuh 경보로도 남는다. 책의 실행에서 4720(계정 생성)은 규칙 60109(수준 8), 4732(Remote Desktop Users 구성원 추가)는 60179(수준 10)로 경보가 되었다. 잠금 정책 변경은 Security에 4739(Lockout Policy modified)로 남는다.'),
 h('결과가 다를 때'),
 p('New-LocalUser가 암호 정책 오류를 내면 net.exe accounts의 Minimum password length를 확인하고 더 긴 암호를 쓴다. 2.7에서 정상 암호로 로그온했는데 4625 SubStatus 0xc000006a가 나오면 계정을 만들 때 입력한 암호가 다르다. Set-LocalUser -Name victim -Password (Read-Host -AsSecureString)으로 다시 지정한다.'))

b.section('2.3  공격 단말에서 터널 열기',
 p('Core 화면의 웹 터미널에서 공격 단말을 연다. 프롬프트가 student@attacker:~$인지 확인한다. 독자 PC의 PowerShell에서 같은 명령을 실행하면 10.20.30.1에 닿지 않는다.'),
 c('mkdir ~/book2-ch02\ncd ~/book2-ch02\npwd','이 장의 목록 파일을 둘 작업 디렉터리를 만든다.','mkdir는 디렉터리를 만든다. 물결표(~)는 현재 사용자의 홈 디렉터리이다. pwd는 현재 위치를 출력한다.','/home/student/book2-ch02가 출력된다.',where=ATK),
 c('ssh -f -N -o ExitOnForwardFailure=yes \\\n  -o ServerAliveInterval=30 \\\n  -L 13389:10.20.70.10:3389 \\\n  -p 2222 student@10.20.30.1','office-pc01을 거쳐 Windows 실습 PC의 3389번으로 가는 터널을 연다.','-L 13389:10.20.70.10:3389는 공격 단말의 13389번으로 들어온 연결을 SSH 서버(office-pc01)가 10.20.70.10:3389로 이어 주게 한다. -N은 원격 명령을 실행하지 않고, -f는 인증이 끝나면 터널을 백그라운드로 보낸다. ExitOnForwardFailure=yes는 포워딩을 만들지 못하면 바로 끝낸다. ServerAliveInterval=30은 30초마다 연결 확인 메시지를 보낸다.','처음 접속하면 호스트 키 확인이 나온다. yes를 입력하고 office-pc01 student 암호를 입력하면 프롬프트가 돌아온다.',where=ATK),
 c('ss -ltn | grep 13389','터널의 입구가 열렸는지 확인한다.','ss -ltn은 대기 중인 TCP 포트를 숫자로 출력한다. grep은 13389가 들어간 줄만 남긴다.','127.0.0.1:13389와 [::1]:13389 두 줄이 LISTEN이다.',where=ATK),
 p('ServerAliveInterval을 빼면 터널이 소리 없이 끊길 수 있다. 업무망으로 가는 SSH는 IPS(Suricata)를 거친다. 책의 Core에서 IPS는 TCP 연결에 10분 동안 패킷이 없으면 그 연결 정보를 지운다. 그 뒤에 온 패킷은 넘기지 않는다. 책의 측정에서는 실습 33 뒤 17분 동안 쉰 터널로 RDP를 보냈을 때 응답이 없었다.'),
 box('field','office-pc01의 SSH 서버는 TCP 포워딩을 허용한다(AllowTcpForwarding yes). 운영 환경의 점프 서버나 업무 PC에서는 이 설정을 끄거나 허용할 목적지를 PermitOpen으로 제한한다. 장악한 내부 PC가 다른 내부 서비스로 가는 통로가 되기 때문이다.'))

b.section('2.4  실습 31 · 잘못된 암호',
 p('victim 계정에 틀린 암호 두 개로 RDP 인증을 시도한다. Hydra는 목록 파일의 암호를 차례로 넣어 보는 인증 시험 도구이다.'),
 c('printf \'%s\\n\' Book2WrongA Book2WrongB > pw-two.txt\ncat pw-two.txt','틀린 암호 두 개를 목록 파일로 만든다.','printf의 %s는 문자열 하나, \\n은 줄바꿈이다. 작은따옴표는 셸이 형식 문자열을 해석하지 않게 묶는다. >는 출력을 파일에 쓴다.','Book2WrongA와 Book2WrongB 두 줄이 출력된다.',where=ATK),
 c('hydra -l victim -P pw-two.txt -t 1 rdp://127.0.0.1:13389','터널을 거쳐 victim 계정에 RDP 인증을 두 번 시도한다.','-l은 계정 하나, -P는 암호 목록 파일, -t 1은 동시 연결 수 1이다. rdp://127.0.0.1:13389는 터널 입구이다.','1 of 1 target completed, 0 valid password found가 출력된다. [WARNING] the rdp module is experimental 줄은 Hydra의 RDP 모듈 안내이다.',where=ATK),
 code('[DATA] attacking rdp://127.0.0.1:13389/\n1 of 1 target completed, 0 valid password found\nHydra (https://github.com/vanhauser-thc/thc-hydra) finished at 2026-12-06 08:15:29'),
 h('이벤트 뷰어에서 4625 찾기'),
 p('Windows에서 이벤트 뷰어를 열고 Windows Logs → Security를 선택한다. 오른쪽 Actions 창의 Filter Current Log...를 누른다. Event IDs 칸에 4625,4740을 입력하고 OK를 누른다. 2.6의 4740도 같은 필터로 본다.'),
 screen('ev-filter-4625','Security 로그 필터 · 4625와 4740.'),
 screen('ev-4625-list','필터 결과.'),
 p('맨 아래 두 줄(17:15:26, 17:15:28)이 실습 31의 기록이다. 맨 아래 줄을 선택하고 아래 창의 Details 탭에서 Friendly View를 고른다. EventData를 아래로 내려 필드를 읽는다.'),
 screen('ev-4625-details','4625 EventData.'),
 table(['필드','값','뜻'],[
 ['Status','0xc000006d','로그온 실패(일반)'],
 ['SubStatus','0xc000006a','계정은 있고 암호가 틀림'],
 ['LogonType','3','네트워크 로그온'],
 ['LogonProcessName / Auth','NtLmSsp / NTLM','NTLM 인증'],
 ['WorkstationName','attacker','클라이언트가 보낸 컴퓨터 이름'],
 ['IpAddress','10.20.70.21','연결을 맺은 상대(터널 출구)']],[42,30,55]),
 p('RDP 로그온인데 LogonType이 10이 아니라 3이다. Hydra는 RDP 연결을 시작하면서 NLA(네트워크 수준 인증)로 자격 증명을 먼저 확인한다. NLA 인증은 원격 세션을 만들기 전의 네트워크 로그온이므로 유형 3으로 남는다. 이 PC는 NLA를 요구하지 않도록 설정되어 있지만(UserAuthentication 0) 클라이언트가 NLA를 쓰면 받아들인다.'),
 p('IpAddress는 office-pc01이다. 2.1의 예상과 비교한다. WorkstationName의 attacker는 공격 단말의 호스트 이름이다. RDP 클라이언트가 NTLM 인증 메시지에 자기 이름을 넣어 보낸다. 공격자가 바꿀 수 있는 값이므로 단독 증거로 쓰지 않고, 다른 기록과 맞춰 본다.'),
 h('PowerShell로 같은 기록 읽기'),
 c('$f = @{ LogName=\'Security\'; Id=4625;\n  StartTime=(Get-Date).AddMinutes(-30) }\nGet-WinEvent -FilterHashtable $f | ForEach-Object {\n  $x = [xml]$_.ToXml(); $d = @{}\n  $x.Event.EventData.Data |\n    ForEach-Object { $d[$_.Name] = $_.\'#text\' }\n  [pscustomobject]@{ Time=$_.TimeCreated; Rec=$_.RecordId;\n    User=$d.TargetUserName; Sub=$d.SubStatus;\n    Type=$d.LogonType; Wks=$d.WorkstationName;\n    Ip=$d.IpAddress } } | Format-Table -AutoSize','최근 30분의 4625에서 계정·SubStatus·유형·출발지만 표로 뽑는다.','ToXml()은 이벤트를 XML 문자열로 바꾸고, [xml]은 그 문자열을 XML 객체로 읽는다. EventData의 Data 요소는 Name 속성과 값을 가진다. 해시 테이블 $d에 이름과 값을 넣고 필요한 필드만 객체로 만든다.','실습 31의 두 줄이 Sub 0xc000006a, Type 3, Wks attacker, Ip 10.20.70.21이다.',where=WPS),
 h('Discover에서 확인'),
 c('agent.name:"office-win01" and data.win.system.eventID:"4625"','Windows 실습 PC의 4625 경보를 찾는다.','data.win.system.eventID는 Wazuh가 Windows 이벤트의 System 영역에서 읽은 이벤트 ID이다.','실습 31의 두 건은 규칙 60122(Logon Failure - Unknown user or bad password, 수준 5)이다.',where=DISC,prefix='Q'),
 screen('discover-4625-list','4625 경보 목록(2.4~2.7의 실습 전체).'),
 p('행 왼쪽의 화살표를 눌러 문서를 펼치면 data.win.eventdata 아래에 이벤트 뷰어와 같은 필드가 있다.'),
 screen('discover-4625-fields','펼친 경보의 data.win.eventdata 필드.',110),
 p('필드 이름 옆의 느낌표 표시는 이 필드가 색인 패턴의 필드 목록에 없다는 뜻이다. 값은 검색할 수 있다. 목록에 넣으려면 Dashboard Management의 색인 패턴에서 필드 목록을 새로 고친다.'))

b.section('2.5  실습 32 · 존재하지 않는 계정',
 p('이번에는 Windows에 없는 계정 이름 세 개로 시도한다. 4625는 같은 이벤트 ID로 남지만 SubStatus가 다르다.'),
 c('printf \'%s\\n\' book2_missing_a book2_missing_b \\\n  book2_missing_c > users-three.txt\ncat users-three.txt','없는 계정 이름 세 개를 목록 파일로 만든다.','C02-07과 같은 형식이다. 줄 끝의 역슬래시는 다음 줄까지 한 명령이라는 뜻이다.','세 이름이 한 줄에 하나씩 출력된다.',where=ATK),
 c('hydra -L users-three.txt -p Book2WrongA -t 1 \\\n  rdp://127.0.0.1:13389','계정 이름 목록과 암호 하나로 RDP 인증을 시도한다.','-L은 계정 이름 목록 파일, -p는 암호 하나이다.','0 valid password found가 출력된다.',where=ATK),
 p('C02-09를 다시 실행한다. 새로 생긴 세 줄은 다음과 같다.'),
 code('Time     Rec  User            Sub        Type Wks      Ip\n17:16:10 2371 book2_missing_a 0xc0000064 3    attacker 10.20.70.21\n17:16:12 2372 book2_missing_b 0xc0000064 3    attacker 10.20.70.21\n17:16:14 2373 book2_missing_c 0xc0000064 3    attacker 10.20.70.21'),
 table(['SubStatus','뜻','조사에서 읽는 것'],[
 ['0xc000006a','계정은 있고 암호가 틀림','실제 계정을 겨냥했다. 암호 대입 또는 사용자의 입력 실수'],
 ['0xc0000064','계정이 없음','계정 이름을 추측하는 중이다. 이름 목록 대입']],[28,40,59]),
 p('Wazuh는 두 경우를 같은 규칙 60122로 경보한다. 규칙 설명도 "Unknown user or bad password"로 같다. 구분하려면 SubStatus 필드로 검색한다.'),
 c('agent.name:"office-win01" and data.win.system.eventID:"4625"\n  and data.win.eventdata.subStatus:"0xc0000064"','없는 계정으로 시도한 4625만 고른다.','and로 조건을 모두 만족하는 문서만 남긴다.','실습 32의 세 건이 나온다. 0xc000006a로 바꾸면 실습 31·33의 victim 기록이 나온다.',where=DISC,prefix='Q'),
 box('blind','이 실습의 계정 이름은 목록 파일에만 있다. Windows에는 그런 계정이 없으므로 지울 계정도 없다. 4625의 TargetUserName은 공격자가 입력한 문자열 그대로이다.'))

b.section('2.6  실습 33 · 계정 잠금',
 p('잠금 정책은 1분 동안 5번 실패하면 1분 동안 잠근다. 앞 실습의 실패가 관찰 기간에 들지 않도록 1분 이상 기다린 뒤 진행한다.'),
 box('predict','틀린 암호 다섯 개를 넣으면 4625는 몇 건, 4740은 몇 건 남을까? 4740은 몇 번째 실패 뒤에 남을까?'),
 c('printf \'%s\\n\' Book2Wrong1 Book2Wrong2 Book2Wrong3 \\\n  Book2Wrong4 Book2Wrong5 > pw-five.txt\nhydra -l victim -P pw-five.txt -t 1 rdp://127.0.0.1:13389','victim에 틀린 암호 다섯 개를 넣어 잠금 기준에 닿게 한다.','C02-07·C02-08과 같은 형식이다.','0 valid password found가 출력된다. 약 9초가 걸린다.',where=ATK),
 c('Get-CimInstance Win32_UserAccount `\n  -Filter "Name=\'victim\' AND LocalAccount=True" |\n  Format-List Name,Disabled,Lockout','victim이 잠겼는지 확인한다.','Win32_UserAccount는 계정의 상태를 돌려주는 CIM 클래스이다. Lockout은 잠긴 상태이면 True이다.','Lockout : True이다. 1분이 지나면 False로 돌아온다.',where=WPS),
 p('이벤트 뷰어의 필터 결과('+ref('ev-4625-list')+')에서 Event ID가 4740인 줄을 선택한다.'),
 screen('ev-4740-general','4740 · General.'),
 screen('ev-4740-details','4740 · Details.'),
 table(['항목','값','읽는 법'],[
 ['Subject','SYSTEM · OFFICE-WIN01$','잠금을 처리한 주체는 이 컴퓨터의 시스템이다'],
 ['Account That Was Locked Out','OFFICE-WIN01\\victim','잠긴 계정'],
 ['Caller Computer Name','attacker','실패를 일으킨 클라이언트의 이름. XML에서는 TargetDomainName 요소']],[44,36,47]),
 p('Caller Computer Name은 XML에서 TargetDomainName 요소에 들어 있다. 요소 이름만 보고 도메인 이름으로 읽지 않는다. 기록 순서는 다음과 같다.'),
 table(['RecordId','시각(KST)','이벤트'],[
 ['2374~2377','17:17:25~17:17:31','4625 네 건(0xc000006a)'],
 ['2378','17:17:33.390','4740 victim'],
 ['2379','17:17:33.390','4625 다섯 번째']],[30,40,57]),
 p('다섯 번째 실패의 4625와 4740은 같은 시각(17:17:33.390)에 기록되었고, 기록 번호는 4740이 하나 앞선다.'),
 h('Wazuh 경보'),
 table(['시각(UTC)','규칙','수준','설명'],[
 ['08:17:31.067','60204','10','Multiple Windows Logon Failures'],
 ['08:17:35.118','60115','9','User account locked out (multiple login errors)']],[30,18,14,65]),
 p('60204는 같은 에이전트에서 60122가 규칙에 정한 횟수(frequency 8)만큼 일어나면 붙는 상위 규칙이다. 책의 실행에서는 실습 31부터 센 60122의 여덟 번째(실습 33의 세 번째 실패)에서 수준 10 경보가 되었다. 계정 이름이 섞여 있어도 같은 에이전트의 60122를 센다.'),
 c('agent.name:"office-win01" and rule.id:("60204" or "60115")','잠금과 연속 실패 경보만 고른다.','괄호 안의 or는 같은 필드의 여러 값 가운데 하나와 일치하면 고른다.','60204와 60115가 한 건씩 나온다.',where=DISC,prefix='Q'),
 screen('discover-60204-60115','잠금과 연속 실패 경보.'))

b.section('2.7  실습 34 · 원격 대화형 로그온',
 p('이번에는 victim의 정상 암호로 RDP 세션을 연다. 공격 단말에는 화면이 없으므로 가상 X 서버 Xvfb 위에서 FreeRDP 3 클라이언트 xfreerdp3를 실행한다. 1분 이상 지나 잠금이 풀렸는지 C02-13으로 먼저 확인한다.'),
 c('xvfb-run -a timeout --foreground --signal=INT 90s \\\n  xfreerdp3 /v:127.0.0.1:13389 /u:victim \\\n  /from-stdin:force /cert:tofu','victim으로 RDP 세션을 90초 동안 연다.','xvfb-run -a는 빈 가상 화면 번호를 골라 명령을 실행한다. timeout --signal=INT 90s는 90초 뒤 인터럽트 신호로 끝낸다. --foreground가 없으면 xfreerdp3가 백그라운드 프로세스 그룹에서 실행되어 암호 입력 프롬프트에서 멈춘다. /from-stdin:force는 접속 전에 터미널에서 암호를 묻는다. /cert:tofu는 처음 본 서버 인증서를 저장하고 이후 바뀌면 거부한다.','Password: 프롬프트에 victim 암호를 입력한다. 입력한 글자는 보이지 않는다. 키보드 배치 경고 두 줄이 나온 뒤 90초 안에 끝난다.',where=ATK),
 p('암호를 명령 줄에 /p:로 넣으면 FreeRDP 3이 "Using /p is insecure" 경고를 낸다. 명령 줄은 프로세스 목록과 셸 기록에 남기 때문이다.'),
 h('이벤트 뷰어에서 victim의 로그온 찾기'),
 p('Security 로그의 Filter Current Log...에서 XML 탭을 연다. Edit query manually를 선택하고 Yes를 누른 뒤 질의를 아래로 바꾼다. 4624와 4634 가운데 TargetUserName이 victim인 기록만 고른다.'),
 code('<QueryList><Query Id="0" Path="Security"><Select Path="Security">\n*[System[(EventID=4624 or EventID=4634)]] and\n*[EventData[Data[@Name=\'TargetUserName\']=\'victim\']]\n</Select></Query></QueryList>'),
 screen('ev-filter-xml-victim','XML 필터 · victim의 4624와 4634.'),
 screen('ev-4624-victim','4624 · 로그온 유형 10.'),
 screen('ev-4624-victim-2','4624 · 출발지와 프로세스.'),
 table(['RecordId','시각(KST)','이벤트','유형','LogonId','내용'],[
 ['2391','17:47:19.514','4624','3','0x11e62c9','NLA 인증. Wks attacker, Ip 10.20.70.21'],
 ['2403','17:47:25.399','4624','10','0x11f1f19','원격 대화형. Wks OFFICE-WIN01, Ip 10.20.70.21, User32 · Negotiate'],
 ['2406','17:47:57.336','4634','10','0x11f1f19','같은 세션의 로그오프'],
 ['2407','17:47:57.639','4634','3','0x11e62c9','NLA 세션의 로그오프']],[18,25,15,17,22,30]),
 p('RDP 로그온은 두 개의 로그온 세션을 만든다. NLA 인증의 유형 3이 먼저 남고, 6초 뒤 원격 대화형 세션의 유형 10이 남는다. 유형 10의 WorkstationName은 대상 컴퓨터 자신(OFFICE-WIN01)이다. 공격 단말의 이름 attacker는 유형 3 기록에만 있다. 두 기록은 IpAddress와 시각으로 잇는다.'),
 p('4634의 TargetLogonId가 4624의 TargetLogonId와 같으면 같은 세션의 끝이다. 계정 이름만 같다고 다른 세션의 로그오프를 이어 붙이지 않는다.'),
 c('quser.exe\nGet-WinEvent -FilterHashtable @{\n  LogName=\'Microsoft-Windows-TerminalServices-LocalSessionManager/Operational\';\n  StartTime=(Get-Date).AddMinutes(-30) } |\n  Format-Table TimeCreated,Id -AutoSize','현재 세션과 원격 세션 관리자의 기록을 확인한다.','quser.exe는 현재 로그온한 사용자 세션을 출력한다. LocalSessionManager/Operational은 세션 생성·연결·끊김을 기록하는 채널이다.','quser에는 docker console 세션 하나만 있다. 채널에는 41(Begin session arbitration, 세션 2)과 40(Session 2 has been disconnected, reason code 12)이 있다.',where=WPS),
 p('책의 실행에서 victim 세션(세션 2)은 로그온 32초 뒤 끝났고 클라이언트도 스스로 종료했다. 콘솔의 Docker 세션은 그대로였다. 세션이 남아 있으면 logoff.exe <세션 ID>로 그 세션만 로그오프한다.'),
 h('Wazuh 경보'),
 table(['이벤트','규칙','수준','설명(앞부분)'],[
 ['4624 유형 3','92657','6','Successful Remote Logon Detected - User:\\victim - NTLM authentication'],
 ['4624 유형 10','92653','3','User: WORKGROUP\\victim logged using Remote Desktop Connection'],
 ['4634 유형 10','67023','3','Non service account logged off.'],
 ['4634 유형 3','60137','3','Windows User Logoff']],[24,15,12,76]),
 c('agent.name:"office-win01" and data.win.system.eventID:"4624"\n  and data.win.eventdata.logonType:"10"','원격 대화형 로그온 경보만 고른다.','data.win.eventdata.logonType은 4624의 LogonType 값이다.','92653 한 건이 나온다. ipAddress는 10.20.70.21, targetLogonId는 0x11f1f19이다.',where=DISC,prefix='Q'),
 p('행을 펼치면 이벤트 뷰어의 4624와 같은 값이 data.win.eventdata 아래에 있다. workstationName은 OFFICE-WIN01이고 attacker는 없다.'),
 screen('discover-4624-type10-fields','유형 10 경보의 data.win.eventdata 필드.',110),
 h('결과가 다를 때'),
 p('Password: 프롬프트 없이 xfreerdp3가 멈추면 --foreground가 빠졌는지 본다. ERRCONNECT_CONNECT_FAILED이면 터널이 없다. C02-06으로 13389를 확인하고 없으면 C02-05를 다시 실행한다. 4625 0xc000006a이면 2.2의 결과가 다를 때를 따른다.'))

b.section('2.8  두 에이전트의 기록 잇기',
 p('Windows 기록만 보면 공격은 office-pc01(10.20.70.21)에서 왔다. office-pc01의 SSH 기록을 함께 보면 실제 출발지가 드러난다.'),
 fig('sources','도식 2-3. 기록마다 남는 출발지와 공격 단말의 흔적.'),
 c('(agent.name:"office-pc01" and data.srcip:"10.20.30.202") or\n(agent.name:"office-win01" and data.win.eventdata.targetUserName:"victim"\n  and data.win.system.eventID:("4625" or "4740" or "4624"))','office-pc01의 SSH 로그인과 Windows의 victim 기록을 한 목록에서 본다.','괄호로 묶은 두 조건 가운데 하나를 만족하면 고른다. data.srcip는 Linux 인증 기록에서 Wazuh가 뽑은 출발지 주소이다.','office-pc01의 5715와 Windows의 victim 경보가 최신순으로 나온다. 실습 32의 없는 계정 기록은 이름 조건에 맞지 않아 빠진다.',where=DISC,prefix='Q'),
 screen('discover-timeline','두 에이전트의 경보 · 최신순.'),
 p('책의 실행에서는 15건이 나왔다. 이 가운데 17:41의 5762(connection reset)는 IPS 시간 제한으로 끊긴 첫 터널이 닫힌 기록이다. 17:42와 17:44의 60122 두 건은 저자가 victim 암호를 잘못 넣은 실패이다. 아래 시간표는 실습 32를 포함해 시각 순서로 정리한 것이다.'),
 table(['시각(UTC)','장비','기록','출발지 단서'],[
 ['08:14:02','office-pc01','5715 sshd 인증 성공(터널)','srcip 10.20.30.202'],
 ['08:15:28~30','office-win01','4625 ×2 (실습 31)','Ip 10.20.70.21 · Wks attacker'],
 ['08:16:12~16','office-win01','4625 ×3, 0xc0000064 (실습 32)','같음'],
 ['08:17:27~35','office-win01','4625 ×5, 60204, 4740 (실습 33)','Caller attacker'],
 ['08:42:14','office-pc01','5715 sshd 인증 성공(터널 다시 열기)','srcip 10.20.30.202'],
 ['08:47:21~27','office-win01','4624 유형 3 · 유형 10 (실습 34)','Ip 10.20.70.21']],[24,22,46,35]),
 p('경보 시각은 Manager가 받은 시각이라 Windows 기록 시각보다 1~2초 늦다. 시간표를 만들 때는 같은 종류의 시각끼리 비교한다.'),
 p('연결 고리는 세 가지이다. Windows 기록의 IpAddress가 office-pc01이다. 그 직전에 office-pc01에 10.20.30.202의 SSH 로그인이 있다. Windows 기록의 클라이언트 이름 attacker가 그 출발지의 호스트 이름과 같다. 이 셋이 맞으면 office-pc01을 거친 접근으로 판단한다. office-pc01의 사용자가 직접 한 시도라면 SSH 로그인이 없고, 클라이언트 이름도 office-pc01이 된다.'),
 box('blind','SSH 터널 안의 RDP 트래픽은 암호화되어 IPS가 내용을 볼 수 없다. office-pc01의 auth.log에도 포워딩 목적지(10.20.70.10:3389)는 기본 로그 수준에서 남지 않는다. 경로는 양쪽 기록의 시각과 주소로 추정한다.'),
 h('조사·대응'),
 p('실패 뒤에 성공이 있다고 해서 암호 대입이 성공했다고 단정하지 않는다. 이 실습의 성공은 독자가 정한 암호를 넣은 것이다. 보고서에는 확인한 사실(누가, 언제, 어디서, 어느 세션)과 추정(대입으로 알아냈는가)을 나눠 쓴다. 대응은 victim의 암호 변경, office-pc01의 student 계정 점검, office-pc01 SSH의 포워딩 제한 순으로 검토한다.'))

b.section('2.9  원상복구',
 p('공격 단말의 터널과 파일, Windows의 잠금 정책을 원래대로 돌린다. 이벤트 로그는 조사 근거이므로 지우지 않는다. victim 계정은 3장에서 다시 쓰므로 남긴다.'),
 c('pgrep -af "ssh -f -N"','백그라운드로 보낸 터널의 프로세스 ID를 찾는다.','pgrep -a는 일치하는 프로세스의 ID와 명령 줄을 출력하고, -f는 명령 줄 전체에서 찾는다.','C02-05의 명령 줄과 그 앞의 숫자(PID)가 한 줄 나온다.',where=ATK),
 c('kill <C02-16의_PID>\nss -ltn | grep 13389','터널을 닫는다.','kill은 지정한 프로세스에 종료 신호(SIGTERM)를 보낸다.','ss 출력이 없다. office-pc01의 auth.log에는 disconnected by user가 남는다.',where=ATK),
 c('cd ~\nrm book2-ch02/pw-two.txt book2-ch02/users-three.txt \\\n  book2-ch02/pw-five.txt\nrmdir book2-ch02','목록 파일과 작업 디렉터리를 지운다.','rm은 파일을, rmdir는 빈 디렉터리를 지운다. 이번 실습에서 만든 파일 이름을 하나씩 지정한다.','rmdir가 오류 없이 끝난다. 파일이 남아 있으면 rmdir가 Directory not empty를 출력한다.',where=ATK),
 c('ls ~/.config/freerdp/server/\nrm ~/.config/freerdp/server/127.0.0.1_13389.pem\nssh-keygen -R "[10.20.30.1]:2222"','xfreerdp3가 저장한 인증서와 SSH가 저장한 호스트 키를 지운다.','/cert:tofu는 서버 인증서를 ~/.config/freerdp/server/<주소>_<포트>.pem에 저장한다. ssh-keygen -R은 known_hosts에서 지정한 호스트의 줄을 지우고 원래 파일을 known_hosts.old로 남긴다.','ls에 127.0.0.1_13389.pem이 보이고, ssh-keygen이 found: line 1, line 2와 updated를 출력한다.',where=ATK),
 c('net.exe accounts /lockoutduration:10\nnet.exe accounts /lockoutwindow:10\nnet.exe accounts /lockoutthreshold:10\nnet.exe accounts','잠금 정책을 C02-01에서 기록한 값으로 되돌린다.','늘릴 때는 잠금 기간을 먼저 바꾼다. 관찰 기간이 잠금 기간보다 길어지면 명령이 거부된다.','Lockout threshold 10, duration 10, window 10이다.',where=WPS),
 table(['점검 항목','확인'],[
 ['13389 LISTEN 없음 · 터널 프로세스 없음',''],
 ['~/book2-ch02 없음 · FreeRDP 인증서 없음',''],
 ['잠금 정책 10·10·10 (C02-01 값과 같음)',''],
 ['quser에 victim 세션 없음',''],
 ['victim 계정 남김(3장에서 사용)','']],[90,37]))

b.section('2장 정리',
 h('핵심 정리'),ul(
 '공격 단말에서 업무망의 RDP로 가는 길은 office-pc01을 거친 SSH 로컬 포트 포워딩이다. Windows 기록의 IpAddress는 터널 출구(10.20.70.21)이다.',
 '4625의 SubStatus 0xc000006a는 암호 오류, 0xc0000064는 없는 계정이다. Wazuh는 둘 다 60122로 경보하므로 subStatus로 구분한다.',
 '잠금 기준에 닿으면 4740(Caller Computer Name)과 60115가 남는다. 연속 실패는 60204(수준 10)로 묶인다.',
 'RDP 로그온은 유형 3(NLA)과 유형 10(원격 대화형) 두 세션을 남긴다. 세션의 끝은 같은 TargetLogonId의 4634로 확인한다.',
 '실제 출발지는 office-pc01의 SSH 로그인(srcip)과 Windows 기록의 클라이언트 이름을 시각으로 이어 찾는다.'),
 h('확인 문제'),ol(
 '4625의 IpAddress가 10.20.70.21이다. 이 주소의 장비가 공격자라고 결론 내려도 되는가? 무엇을 더 확인하는가?',
 '같은 시각대에 60122 경보가 열 건 있다. 계정 이름 추측인지 특정 계정의 암호 대입인지 어떻게 구분하는가?',
 '4740의 XML에서 TargetDomainName이 attacker이다. 이 값은 무엇인가?',
 'victim의 4624가 두 건 있다. 하나는 유형 3, 하나는 유형 10이다. 원격 데스크톱 세션의 종료를 확인하려면 어느 기록의 무엇을 쓰는가?',
 '터널을 연 지 20분 뒤 RDP 연결이 응답 없이 실패했다. 공격 단말의 ss에는 13389가 LISTEN이다. 무엇을 의심하는가?'),
 h('확인 문제 해설'),ol(
 '안 된다. 10.20.70.21은 연결을 맺은 상대일 뿐이다. 같은 시각대 office-pc01의 SSH 로그인 기록(5715의 srcip)과 4625의 WorkstationName을 함께 본다.',
 'data.win.eventdata.subStatus를 본다. 0xc0000064가 여러 이름에 걸쳐 있으면 이름 추측, 0xc000006a가 한 계정에 몰려 있으면 그 계정의 암호 대입이다.',
 'Caller Computer Name이다. 실패를 일으킨 클라이언트가 보낸 컴퓨터 이름이 이 요소에 들어간다. 도메인 이름이 아니다.',
 '유형 10 기록의 TargetLogonId(예: 0x11f1f19)와 같은 값을 가진 4634를 찾는다.',
 '터널 SSH 연결이 IPS의 흐름 시간 제한(10분)으로 끊긴 경우이다. ServerAliveInterval 없이 연 터널이면 닫고 C02-05로 다시 연다.'),
 h('더 읽을거리'),
 p('4625의 Status·SubStatus 코드와 필드 설명이다.'),link('Microsoft Learn · 4625(F): An account failed to log on','https://learn.microsoft.com/previous-versions/windows/it-pro/windows-10/security/threat-protection/auditing/event-4625'),
 p('4740 필드 설명이다. Caller Computer Name의 위치를 확인한다.'),link('Microsoft Learn · 4740(S): A user account was locked out','https://learn.microsoft.com/previous-versions/windows/it-pro/windows-10/security/threat-protection/auditing/event-4740'),
 p('OpenSSH의 로컬 포워딩(-L)과 서버 쪽 제한(AllowTcpForwarding, PermitOpen) 설명이다.'),link('OpenBSD manual · ssh(1)','https://man.openbsd.org/ssh'))

b.section('2장 참고 자료',
 h('[1] xOC Range Core 릴리스'),
 p('공격 단말에 FreeRDP 3과 Xvfb를 넣은 릴리스이다. 결정 기록은 docs/adr/0013-practice-attack-terminal.md에 있다.'),
 link('xOC Range Core 릴리스 · '+RELEASE,'https://github.com/mrgrit/hack_ir_release/releases'),
 h('[2] FreeRDP'),
 link('FreeRDP · xfreerdp 명령 줄','https://github.com/FreeRDP/FreeRDP/wiki/CommandLineInterface-(1.1-and-later)'),
 h('[3] THC Hydra'),
 link('vanhauser-thc/thc-hydra','https://github.com/vanhauser-thc/thc-hydra'))

if __name__=='__main__':
    b.save()
