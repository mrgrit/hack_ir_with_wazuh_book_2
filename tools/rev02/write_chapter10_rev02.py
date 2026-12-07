"""REV02 chapter 10 (book 2): collection outages and active response. Every output quoted here was measured on the
xoc-core VM (192.168.0.37, release xocrange-core-20261206-e35bea5, 2026-12-07 05:39~07:53 KST). Measurements are in
editorial/rev02/chapter10-measure.md, the plan in chapter10-plan.md."""
from rev02_common import *
b=Chapter(10,'수집 장애와 자동 대응');c=b.command
fig=lambda name,cap:image(f'assets/figures/rev02/chapter10/{name}.png',cap)
from chapter10_screens import screen, ref
RELEASE='xocrange-core-20261206-e35bea5'
WPS='Windows 실습 PC · 관리자 PowerShell';DISC='독자 PC · Discover';SIEM='siem 컨테이너 · 셸'
ATK='공격 단말 · student 셸';CORE='Core VM · ccc 터미널';OPC='office-pc01 컨테이너 · 셸'
CONF="'C:\\Program Files (x86)\\ossec-agent\\ossec.conf'"

b.section('10장  수집 장애와 자동 대응',
 p('지금까지는 경보가 온다는 것을 전제로 조사했다. 이 장은 그 전제를 확인한다. 에이전트가 멈추면 무엇이 남고 무엇이 사라지는지 본다. 그리고 Wazuh가 경보를 보고 직접 조치하는 자동 대응(Active Response)이 실제로 무엇을 바꾸는지 본다.'),
 p('수집 장애는 두 가지로 나눈다. 에이전트를 서비스 관리자로 멈추면 에이전트가 Manager에 "멈춘다"고 알린다. 프로세스가 갑자기 죽으면 아무것도 알리지 못한다. 두 경우에 Manager가 언제 알아차리는지, 멈춘 동안 생긴 Windows 기록이 나중에 들어오는지 확인한다.'),
 h('학습 목표'),ul('Manager의 연결 상태와 에이전트의 연결 설정을 확인한다.','정상 중지(506 · 503)에서 멈춘 동안의 기록이 수집되는지 확인한다.','비정상 종료에서 504가 나기까지의 시간을 잰다.','SSH 무차별 대입이 firewall-drop으로 이어지는 과정을 iptables와 실행 기록으로 확인한다.','자동 대응의 위험과 설정 점검 항목을 설명한다.'),
 fig('roadmap','도식 10-1. 10장 학습 순서.'),
 h('준비와 완료 기준'),
 table(['항목','내용'],[
 ['실행 위치','Windows 실습 PC의 관리자 PowerShell, Core VM 터미널, siem · office-pc01 컨테이너 셸, 공격 단말, 독자 PC의 Discover'],
 ['선행 조건','9장을 마쳤다. Core가 '+RELEASE+' 이상이다.'],
 ['소요 시간','약 70분(10.3에서 약 30분을 기다린다)'],
 ['완료 기준','10.6의 점검표를 모두 확인한다.'],
 ['결과가 다를 때','각 절의 "결과가 다를 때"와 부록 B를 따른다.']],[29,98]),
 box('field','이 장은 Windows 실습 PC의 Wazuh 에이전트를 두 번 멈춘다. 10.4에서는 공격 단말의 주소가 3분 동안 office-pc01에서 차단된다. 그동안 2장의 SSH 터널도 끊긴다. 업무용 PC에서는 하지 않는다. Defender는 켠 채로 둔다.'),
 brk=True,level='chapter')

b.section('10.1  기준값',
 p('C01-02로 siem 컨테이너 셸에 들어가 에이전트 목록을 본다.'),
 c('/var/ossec/bin/agent_control -l','Manager에 등록된 에이전트와 연결 상태를 본다.','agent_control은 Manager의 에이전트 관리 도구이다. -l은 목록이다.','세 줄이 모두 Active이다.',where=SIEM),
 code('   ID: 000, Name: xoc-manager (server), IP: 127.0.0.1, Active/Local\n   ID: 001, Name: office-pc01, IP: any, Active\n   ID: 002, Name: office-win01, IP: any, Active'),
 c("grep -n 'disconnection\\|firewall-drop' /var/ossec/etc/ossec.conf",'연결 끊김 판정 설정과 자동 대응 설정을 찾는다.','agents_disconnection_time은 마지막 연락 뒤 몇 분이 지나면 끊김으로 볼지 정한다. firewall-drop은 출발지 주소를 방화벽으로 막는 자동 대응 스크립트이다.','firewall-drop 두 줄만 나온다.',where=SIEM),
 code('21:  <command><name>firewall-drop</name><executable>firewall-drop</executable><timeout_allowed>yes</timeout_allowed></command>\n22:  <active-response><command>firewall-drop</command><location>local</location><rules_id>5712,5763</rules_id><timeout>180</timeout></active-response>'),
 p('끊김 판정 설정은 없다. 기본값을 쓴다는 뜻이다. 22행은 5712 · 5763 경보가 나면 경보를 낸 에이전트(local)에서 firewall-drop을 실행하고 180초 뒤 되돌린다는 설정이다. 두 규칙은 SSH 무차별 대입이다.'),
 p('Windows 실습 PC에서 에이전트의 연결 설정과 서비스 복구 설정을 본다.'),
 c("Get-Content "+CONF+" | Select-String -Pattern '<notify_time>' -Context 0,2 |\n  ForEach-Object { $_.Line.Trim(); $_.Context.PostContext.Trim() }",'에이전트가 Manager에 연락하는 간격을 본다.','notify_time은 에이전트가 살아 있다고 알리는 간격(초), time-reconnect는 응답이 없을 때 다시 연결하는 간격(초)이다.','세 줄이 나온다.',where=WPS),
 code('<notify_time>20</notify_time>\n<time-reconnect>60</time-reconnect>\n<auto_restart>yes</auto_restart>'),
 c('sc.exe qfailure WazuhSvc','서비스가 갑자기 끝났을 때 Windows가 다시 시작하는지 본다.','qfailure는 서비스 복구 설정을 출력한다. 복구 동작이 있으면 FAILURE_ACTIONS 줄이 나온다.','RESET_PERIOD 0과 빈 두 줄이 나온다.',where=WPS),
 code('[SC] QueryServiceConfig2 SUCCESS\n\nSERVICE_NAME: WazuhSvc\n        RESET_PERIOD (in seconds)    : 0\n        REBOOT_MESSAGE               :\n        COMMAND_LINE                 :'),
 p('복구 동작이 없다. 에이전트 프로세스가 죽으면 누가 다시 시작하기 전까지 멈춰 있다.'),
 h('결과가 다를 때'),
 p('office-win01이 Active가 아니면 1장 1.6으로 에이전트를 다시 시작한다. 22행이 없으면 Core 릴리스를 확인한다.'))

b.section('10.2  정상 중지',
 box('predict','에이전트를 멈춘 동안 Windows에 보안 기록이 생기면, 다시 시작한 뒤 Wazuh에 들어올까?'),
 c("$t10 = Get-Date\nStop-Service WazuhSvc\nGet-Service WazuhSvc | Format-Table Name,Status",'Wazuh 에이전트 서비스를 멈춘다.','Stop-Service는 서비스 관리자를 거쳐 서비스를 멈춘다. 에이전트는 끝나기 전에 Manager에 멈춘다고 알린다.','Stopped가 나온다.',where=WPS),
 c("/var/ossec/bin/agent_control -i 002 | grep -E 'Status|Last keep'",'siem 컨테이너 셸에서 office-win01의 상태를 본다.','-i는 에이전트 한 대의 정보이다. Last keep alive는 마지막 연락 시각(유닉스 시간)이다.','Disconnected가 나온다.',where=SIEM),
 code('   Status:     Disconnected\n   Last keep alive:     1796589591'),
 p('멈춘 지 몇 초 만에 Disconnected가 된다. 에이전트가 알렸기 때문이다.'),
 c("auditpol /set /subcategory:\"Process Creation\" /success:enable\nGet-WinEvent -FilterHashtable @{ LogName='Security'; Id=4719; StartTime=$t10 } |\n  Format-Table RecordId,TimeCreated -AutoSize",'에이전트가 멈춘 동안 감사 정책을 바꿔 보안 기록을 하나 만든다.','8장의 C08-08과 같은 설정이다. 4719는 감사 정책 변경이며 Wazuh에서는 60112(수준 8)이다.','4719 한 줄이 나온다. 책의 실행에서는 4046, 05:39:59였다.',where=WPS),
 code('RecordId TimeCreated\n-------- -----------\n    4046 12/7/2026 5:39:59 AM'),
 c("Start-Service WazuhSvc\nGet-Service WazuhSvc | Format-Table Name,Status",'에이전트를 다시 시작한다.','Start-Service는 서비스를 시작한다.','Running이 나온다.',where=WPS),
 p('Discover의 시간 범위를 실습 시각 앞뒤 3분으로 잡는다. 책의 실행은 05:39~05:42(KST)였다.'),
 c('agent.name:"office-win01" and rule.id:(506 or 503)','에이전트 중지 · 시작 경보를 찾는다.','506은 Wazuh agent stopped., 503은 Wazuh agent started.이다. 둘 다 수준 3이다.','두 건이 나온다.',where=DISC,prefix='Q'),
 screen('discover-agent-stop','506 · 503 에이전트 중지와 시작.'),
 p('506은 05:40:00, 503은 05:40:22이다. 그 사이 22초 동안 office-win01에서는 경보가 오지 않았다. 이제 그 사이에 생긴 4719를 찾는다.'),
 c('agent.name:"office-win01" and data.win.system.channel:"Security" and data.win.system.eventRecordID:(4045 or 4046 or 4047 or 4048)','Security 기록 번호로 4046 앞뒤를 찾는다.','eventRecordID는 Windows 로그의 기록 번호이다. 한 로그 안에서 1씩 늘어난다.','4047 · 4048 두 건만 나온다.',where=DISC,prefix='Q'),
 screen('discover-gap','4046이 없다 · 4047부터 수집.'),
 p('4046은 Discover에 없다. Manager의 archives.json(경보가 되지 않은 이벤트까지 남기는 파일)에도 없다. 에이전트는 다시 시작한 뒤에 생긴 4047부터 읽었다. 멈춘 동안 생긴 기록은 Windows에만 남는다.'),
 box('blind','감사 정책을 바꾼 기록은 공격자가 흔적을 줄일 때도 남는다. 에이전트를 멈추고 감사 정책을 바꾼 뒤 다시 시작하면 Wazuh에는 506 · 503만 보인다. 506 · 503 사이의 시간은 Windows의 원본 기록으로 메운다.'),
 c('auditpol /set /subcategory:"Process Creation" /success:disable','감사 정책을 되돌린다.','8장의 C08-12와 같다.','The command was successfully executed.가 나온다.',where=WPS),
 h('결과가 다를 때'),
 p('4047이 4688이 아니라 다른 이벤트여도 된다. 다시 시작한 뒤 첫 Security 기록이 무엇이든 4046이 없다는 것이 요점이다. 감사를 켠 채 에이전트를 다시 시작했으므로 SCA 19010(수준 3)이 함께 날 수 있다. 8장에서 본 것과 같다.'))

b.section('10.3  비정상 종료',
 p('이번에는 에이전트 프로세스를 강제로 끝낸다. 에이전트는 Manager에 아무것도 알리지 못한다.'),
 c("$k10 = Get-Date\nStop-Process -Name wazuh-agent -Force\nStart-Sleep 3\nGet-Service WazuhSvc | Format-Table Name,Status\nGet-WinEvent -FilterHashtable @{ LogName='System'; ProviderName='Service Control Manager'; StartTime=$k10 } |\n  Format-Table Id,RecordId,TimeCreated,Message -AutoSize -Wrap",'에이전트 프로세스를 강제로 끝내고 서비스 관리자의 기록을 본다.','Stop-Process -Force는 프로세스를 바로 끝낸다. 7034는 서비스가 예기치 않게 끝났다는 System 로그 기록이다.','Stopped와 7034 한 줄이 나온다.',where=WPS),
 code('Name      Status\n----      ------\nWazuhSvc Stopped\n\n  Id RecordId TimeCreated          Message\n  -- -------- -----------          -------\n7034      637 12/7/2026 5:41:28 AM The Wazuh service terminated unexpectedly.  It has done this 1 time(s).'),
 c("/var/ossec/bin/agent_control -i 002 | grep -E 'Status|Last keep'",'siem 컨테이너 셸에서 상태를 본다. 1분마다 다시 실행한다.','C10-06과 같다.','처음에는 Active가 나온다.',where=SIEM),
 code('   Status:     Active\n   Last keep alive:     1796589683'),
 p('에이전트가 죽었는데도 Manager는 Active라고 한다. 마지막 연락(1796589683, 05:41:23)부터 기본값 시간이 지나야 끊김으로 본다. 책의 실행에서는 05:41:28에 죽은 뒤 06:06까지 30초마다 확인한 결과가 모두 Active였다. 504는 06:09:59에 났다. 죽은 지 약 28분 30초이다.'),
 screen('agents-disconnected','에이전트 목록 · office-win01 Disconnected.'),
 c('agent.name:"office-win01" and rule.id:504','끊김 경보를 찾는다.','504는 Wazuh agent disconnected.(수준 3)이다. Manager가 끊김으로 판정할 때 난다.','한 건이 나온다.',where=DISC,prefix='Q'),
 screen('discover-504','504 · Wazuh agent disconnected.'),
 fig('outage','도식 10-2. 정상 중지와 비정상 종료.'),
 table(['항목','정상 중지','비정상 종료'],[
 ['방법','Stop-Service','Stop-Process -Force'],
 ['System 로그','남지 않음(7036 없음)','7034(예기치 않게 끝남)'],
 ['Wazuh 경보','506 · 2초 뒤','504 · 약 28분 뒤'],
 ['Manager 상태','바로 Disconnected','그동안 Active'],
 ['멈춘 동안 기록','수집 안 됨','수집 안 됨']],[30,48,49]),
 p('비정상 종료에서는 약 28분 동안 Manager 화면이 정상처럼 보인다. 그 사이 Windows에서 일어난 일은 경보가 되지 않는다. 504는 수준 3이라 경보 목록에서 눈에 띄지 않는다. 504와 7034를 함께 찾는 습관이 필요하다.'),
 c("Start-Service WazuhSvc\nGet-Service WazuhSvc | Format-Table Name,Status",'에이전트를 다시 시작한다.','C10-08과 같다.','Running이 나온다. 잠시 뒤 503이 난다.',where=WPS),
 h('결과가 다를 때'),
 p('Stop-Process가 Access is denied를 내면 관리자 PowerShell이 아니다. 35분이 지나도 Active이면 C10-11의 Last keep alive가 바뀌는지 본다. 바뀌면 에이전트가 다시 살아난 것이다.'))

b.section('10.4  자동 대응',
 p('2장에서 연 공격 단말로 office-pc01의 SSH(10.20.30.1:2222)에 없는 계정으로 로그인을 반복한다. 먼저 office-pc01의 방화벽 규칙을 본다. Core VM 터미널에서 office-pc01 컨테이너 셸로 들어간다.'),
 c('sudo docker exec -it \\\n  xoc-core-security-path-office-pc-1 /bin/bash','office-pc01 컨테이너의 셸로 들어간다.','C01-02와 같은 형식이다. 컨테이너 이름만 다르다.','프롬프트가 root@office-pc01로 바뀐다.',where=CORE),
 c('iptables -S INPUT','들어오는 연결의 방화벽 규칙을 본다.','iptables -S는 규칙을 명령 형식으로 출력한다. INPUT은 이 컴퓨터로 들어오는 패킷이다.','-P INPUT ACCEPT 한 줄이다.',where=OPC),
 code('-P INPUT ACCEPT'),
 box('predict','없는 계정으로 열 번 로그인하면 몇 번째에 차단될까? 차단되면 Hydra는 어떻게 보일까?'),
 c("printf '%s\\n' Book2Bad1 Book2Bad2 Book2Bad3 Book2Bad4 Book2Bad5 \\\n  Book2Bad6 Book2Bad7 Book2Bad8 Book2Bad9 Book2Bad10 > pw-ten.txt\ntimeout 120 hydra -l book2_nouser -P pw-ten.txt -t 1 ssh://10.20.30.1:2222",'없는 계정 book2_nouser에 틀린 암호 열 개를 넣는다.','2장의 Hydra와 같은 형식이다. ssh://는 SSH 모듈이다. timeout 120은 2분 뒤 끝낸다.','열 번을 끝내지 못하고 2분 뒤 끝난다.',where=ATK),
 code('[DATA] attacking ssh://10.20.30.1:2222/\n[STATUS] 6.00 tries/min, 6 tries in 00:01h, 4 to do in 00:01h, 1 active\nThe session file ./hydra.restore was written. Type "hydra -R" to resume session.'),
 p('Hydra는 여섯 번을 시도한 뒤 멈췄다. 응답이 오지 않아 기다리다 timeout에 끝났다. 공격 단말에서 office-pc01에 닿는지 본다.'),
 c("timeout 5 bash -c '</dev/tcp/10.20.30.1/2222'; echo $?",'SSH 포트에 TCP 연결이 되는지 본다.','bash의 /dev/tcp/주소/포트는 그 포트로 TCP 연결을 연다. timeout 5는 5초 뒤 끝내고 124를 돌려준다. 0이면 연결됐다는 뜻이다.','124가 나온다.',where=ATK),
 code('124'),
 c("iptables -S INPUT\nsed -n 's/^\\(.\\{19\\}\\).*\"command\":\"\\([a-z_]*\\)\".*/\\1 \\2/p' /var/ossec/logs/active-responses.log",'office-pc01 셸에서 방화벽 규칙과 자동 대응 실행 기록을 본다.','active-responses.log는 에이전트가 자동 대응 스크립트를 실행한 기록이다. sed는 각 줄에서 시각과 command 값만 뽑는다.','DROP 규칙 한 줄과 add · check_keys · continue가 나온다.',where=OPC),
 code('-P INPUT ACCEPT\n-A INPUT -s 10.20.30.202/32 -j DROP\n2026/12/06 20:42:02 add\n2026/12/06 20:42:02 check_keys\n2026/12/06 20:42:02 continue'),
 p('공격 단말의 주소 10.20.30.202가 막혔다. 같은 규칙이 FORWARD에도 들어간다. 시각은 UTC로 05:42:02(KST)이다. add는 차단 요청, check_keys는 같은 주소가 이미 막혀 있는지 묻는 단계, continue는 실제로 막으라는 응답이다.'),
 c('agent.name:"office-pc01" and rule.id:(5710 or 5712 or 5758)','차단을 일으킨 SSH 경보를 찾는다.','5710은 없는 계정 로그인 시도(수준 5), 5712는 2분 안에 5710이 8번(수준 10), 5758은 한 연결에서 인증 횟수 초과(수준 8)이다.','11건이 나온다.',where=DISC,prefix='Q'),
 screen('discover-ssh-ar','5710 × 9 · 5712 · 5758(office-pc01).'),
 p('5710이 05:41:48부터 쌓이고 05:42:02에 5712가 났다. 같은 초에 firewall-drop이 실행됐다. data.srcip는 10.20.30.202이다. fw가 주소를 바꾸지 않고 넘기므로 office-pc01은 공격 단말의 주소를 그대로 본다.'),
 fig('ar','도식 10-3. 5712에서 차단까지.'),
 p('3분을 기다린 뒤 다시 본다.'),
 c("timeout 5 bash -c '</dev/tcp/10.20.30.1/2222'; echo $?",'차단이 풀렸는지 본다.','C10-16과 같다.','0이 나온다.',where=ATK),
 code('0'),
 p('office-pc01 셸에서 C10-17을 다시 실행하면 DROP 줄이 없고 마지막에 2026/12/06 20:45:03 delete가 있다. add부터 181초이다. 설정의 180초에 스크립트 실행 시간이 더해진다.'),
 box('blind','자동 대응에는 Wazuh 경보가 없다. Wazuh는 active-responses.log를 읽으면 651 · 652(차단 · 해제) 경보를 낸다. office-pc01은 이 파일을 수집하지 않는다. 그래서 Discover에서는 5712까지만 보인다. 차단이 실제로 됐는지는 대상 PC의 iptables와 실행 기록으로 확인한다.'),
 h('결과가 다를 때'),
 p('5712가 없고 5710만 있으면 2분 안에 여덟 번을 채우지 못한 것이다. Hydra를 다시 실행한다. 124가 아니라 0이 나오면 C10-17의 DROP 줄을 본다. 2장의 SSH 터널이 열려 있으면 차단 동안 터널도 끊긴다.'))

b.section('10.5  자동 대응의 위험',
 p('자동 대응은 사람이 보기 전에 조치한다. 빠른 대신 잘못 막을 수 있다. 이 실습망의 설정을 기준으로 점검 항목을 정리한다.'),
 table(['항목','이 실습망','위험','점검'],[
 ['white_list','없음(ossec.log: No IP in the white list)','관리 단말 · 감시 서버도 막힐 수 있다','막으면 안 되는 주소를 넣는다'],
 ['location','local(경보를 낸 에이전트)','다른 PC는 같은 주소를 계속 받는다','all · defined-agent와 비교한다'],
 ['timeout','180초','풀린 뒤 다시 시도할 수 있다','반복되면 사람이 판단한다'],
 ['출발지 주소','fw가 바꾸지 않음','NAT 뒤라면 여러 사용자가 한 주소','주소를 누가 쓰는지 확인한다'],
 ['기록','active-responses.log 수집 안 함','차단이 경보로 남지 않는다','localfile을 추가하면 651 · 652']],[22,36,36,33]),
 p('2장에서 공격 단말은 office-pc01을 거쳐 Windows로 SSH 터널을 열었다. 같은 주소에서 무차별 대입이 일어나면 그 터널도 3분 동안 끊긴다. 업무망이라면 관리자의 정상 연결이 끊긴 것이다.'),
 box('field','자동 대응은 규칙 하나와 대상 하나부터 시작한다. 차단 기록을 수집해 경보로 남기고, 차단된 주소를 매일 확인한다. 반복 차단되는 주소는 사람이 판단해 영구 조치한다.'))

b.section('10.6  되돌리기와 경보 한눈에',
 c('rm -f pw-ten.txt hydra.restore\nls','공격 단말에서 이 장에서 만든 파일을 지운다.','rm -f는 파일을 지운다. 없으면 조용히 넘어간다.','pw-ten.txt와 hydra.restore가 목록에 없다.',where=ATK),
 c("Get-Service WazuhSvc,Sysmon64,WinDefend | Format-Table Name,Status\nauditpol /get /subcategory:\"Process Creation\"",'Windows 실습 PC의 서비스와 감사 정책을 확인한다.','C10-09에서 되돌린 감사 정책이 No Auditing인지 본다.','세 서비스 Running과 No Auditing이 나온다.',where=WPS),
 p('Discover의 시간 범위를 05:39~07:54(KST)로 잡고 이 장의 경보를 모은다.'),
 c('(agent.name:"office-win01" and rule.id:(506 or 503 or 504)) or (agent.name:"office-pc01" and rule.id:(5712 or 5758))','이 장의 수집 장애 · 자동 대응 경보를 모두 본다.','괄호로 두 조건을 묶고 or로 잇는다.','6건이 나온다.',where=DISC,prefix='Q'),
 screen('discover-ch10-alerts','10장 실습의 경보.'),
 table(['시각(KST)','Wazuh','수준','내용'],[
 ['05:40:00','506','3','office-win01 정상 중지'],
 ['05:40:22','503','3','다시 시작(4046 수집 안 됨)'],
 ['05:42:02','5712','10','office-pc01 SSH 무차별 대입 → firewall-drop'],
 ['05:42:06','5758','8','인증 횟수 초과'],
 ['06:09:59','504','3','office-win01 끊김(약 28분 뒤)'],
 ['07:52:42','503','3','다시 시작(C10-12)']],[24,20,14,69]),
 p('책의 실행에서는 504 뒤 바로 C10-12를 실행하지 못해 503이 07:52:42에 났다. 수집이 끊긴 시간은 506 · 504와 다음 503 사이이다. 그 사이의 Windows 기록은 Wazuh에 없다. 차단은 경보가 아니었다.'),
 table(['점검 항목','확인'],[
 ['506 · 503 · 504의 시각을 사건 노트에 적었다',''],
 ['4046이 Discover에 없음을 확인했다',''],
 ['firewall-drop add · delete 시각과 DROP 규칙을 적었다',''],
 ['공격 단말에서 0(연결됨)이 나온다',''],
 ['WazuhSvc · Sysmon64 · WinDefend Running, 감사 No Auditing','']],[90,37]))

b.section('10장 정리',
 h('핵심 정리'),ul(
 '정상 중지는 506이 바로 나고 Manager가 바로 Disconnected로 본다.',
 '비정상 종료는 기본값 시간이 지나야 504가 난다. 그동안 Manager는 Active라고 한다.',
 '에이전트가 멈춘 동안의 Windows 기록은 다시 시작해도 수집되지 않았다. 기록 번호의 빈칸으로 찾는다.',
 '5712는 firewall-drop을 실행해 출발지 주소를 180초 동안 막는다.',
 '차단은 경보가 아니다. 대상 PC의 iptables와 active-responses.log로 확인한다.',
 '자동 대응 전에 white_list · location · timeout · 출발지 주소를 점검한다.'),
 h('확인 문제'),ol(
 'office-win01의 경보가 30분째 없다. Manager 상태는 Active이다. 이 PC는 정상인가?',
 '506과 503이 22초 간격으로 있다. 그 사이에 무엇을 확인해야 하는가?',
 '504가 났다. Windows에서 무엇을 찾아 원인을 구분하는가?',
 '5712가 났다. 출발지가 실제로 막혔는지 어떻게 확인하는가?',
 'firewall-drop이 관리자의 주소를 막았다. 설정에서 무엇을 고치는가?',
 'Discover에 651 · 652가 없다. 자동 대응이 실행되지 않은 것인가?'),
 h('확인 문제 해설'),ol(
 '알 수 없다. 비정상 종료 뒤 기본값 시간 동안은 Active로 보인다. agent_control의 Last keep alive가 바뀌는지, Windows에서 WazuhSvc와 7034를 본다.',
 '그 사이 Windows에 생긴 기록이다. Wazuh에는 없으므로 Get-WinEvent로 같은 시간대의 Security · System · Sysmon 기록을 본다.',
 'System 로그의 7034(예기치 않게 끝남)를 찾는다. 이 PC에서는 Stop-Service로 멈췄을 때 System 로그에 아무 기록도 남지 않았다. 7034가 없으면 그 시각의 네트워크 · 전원 기록을 본다.',
 '대상 PC에서 iptables -S와 active-responses.log를 본다. 공격 단말에서 연결 시험으로 확인할 수도 있다.',
 'white_list에 관리자의 주소를 넣는다. 규칙 · 대상 범위(location)와 timeout도 함께 본다.',
 '아니다. office-pc01은 active-responses.log를 수집하지 않는다. 대상 PC의 기록을 본다.'),
 h('더 읽을거리'),
 p('에이전트 연결 상태와 끊김 판정이다.'),
 link('Wazuh 문서 · Agent connection','https://documentation.wazuh.com/current/user-manual/agent/agent-management/agent-connection.html'),
 p('자동 대응의 설정과 기본 스크립트이다.'),
 link('Wazuh 문서 · Active Response','https://documentation.wazuh.com/current/user-manual/capabilities/active-response/index.html'),
 p('Windows 서비스 관리자의 동작이다.'),
 link('Microsoft Learn · Service Control Manager events','https://learn.microsoft.com/windows/win32/services/service-control-manager'))

b.section('10장 참고 자료',
 h('[1] xOC Range Core 릴리스'),
 p('이 장의 실측에 쓴 Core 릴리스이다. 10장을 위해 Core를 바꾸지 않았다. firewall-drop 설정은 Core에 들어 있다.'),
 link('xOC Range Core 릴리스 · '+RELEASE,'https://github.com/mrgrit/hack_ir_release/releases'),
 h('[2] Wazuh 규칙'),
 p('503 · 504 · 506은 0015-ossec_rules.xml, 5710 · 5712 · 5758은 0095-sshd_rules.xml, 651 · 652는 0015-ossec_rules.xml의 active response 규칙이다.'))

if __name__=='__main__':
    b.save()
