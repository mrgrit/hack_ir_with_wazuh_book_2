"""REV02 chapter 11 (book 2): network alerts and the daily review. Every output quoted here was measured on the
xoc-core VM (192.168.0.37, release xocrange-core-20261206-54bb7b2, 2026-12-07 21:12~21:40 KST). Measurements are in
editorial/rev02/chapter11-measure.md, the plan in chapter11-plan.md."""
from rev02_common import *
b=Chapter(11,'네트워크 경보와 일일 관제');c=b.command
fig=lambda name,cap:image(f'assets/figures/rev02/chapter11/{name}.png',cap)
from chapter11_screens import screen, ref
RELEASE='xocrange-core-20261206-54bb7b2'
DISC='독자 PC · Discover';ATK='공격 단말 · student 셸';CORE='Core VM · ccc 터미널';IPS='ips 컨테이너 · 셸'
W="-s -o /dev/null -w '%{http_code} %{time_total}\\n' --max-time 5"
IPQ='data.network.source.ip:"10.20.30.202" or data.src_ip:"10.20.30.202" or\n  data.srcip:"10.20.30.202" or data.transaction.remote_address:"10.20.30.202"'
LV='rule.level:(10 or 11 or 12 or 13 or 14 or 15)'

b.section('11장  네트워크 경보와 일일 관제',
 p('지금까지는 Windows 실습 PC 한 대의 기록을 봤다. 공격은 PC에 닿기 전에 네트워크를 지난다. 그 길에는 방화벽, IPS, 웹 방화벽(WAF)이 있고 각자 기록을 남긴다. 이 장은 요청 하나가 이 장비들을 지나며 남긴 기록을 Wazuh에서 이어 본다.'),
 p('뒤의 두 절은 매일 하는 일이다. 경보에 붙은 MITRE ATT&CK 태그가 무엇을 뜻하는지 확인하고, 하루 동안 쌓인 높은 수준의 경보를 원인별로 나눈다.'),
 h('학습 목표'),ul('실습망의 네트워크 센서(방화벽 · IPS · WAF · 웹 서버)의 위치와 역할을 확인한다.','IPS가 막은 요청과 WAF가 막은 요청을 각 센서의 기록으로 구분한다.','한 출발지 주소를 센서마다 다른 필드 이름으로 찾는다.','ATT&CK 태그가 규칙 작성자의 분류임을 실제 경보로 확인한다.','하루치 고위험 경보를 원인 · 담당 · 다음 조치로 나눈다.'),
 fig('roadmap','도식 11-1. 11장 학습 순서.'),
 h('준비와 완료 기준'),
 table(['항목','내용'],[
 ['실행 위치','Core VM 터미널, ips 컨테이너 셸, 웹 터미널의 공격 단말, 독자 PC의 Discover와 MITRE ATT&CK 화면'],
 ['선행 조건','10장을 마쳤다. Core가 '+RELEASE+' 이상이다.'],
 ['소요 시간','약 50분'],
 ['완료 기준','11.6의 점검표를 모두 확인한다.'],
 ['결과가 다를 때','각 절의 "결과가 다를 때"와 부록 B를 따른다.']],[29,98]),
 box('field','이 장의 요청 세 개는 실습망의 web 서버(10.20.32.80)로만 보낸다. 두 번째 요청은 실습망이 점검용으로 만든 표식 머리글을 쓴다. 세 번째 요청은 SQL 삽입 모양의 문자열이다. 업무망이나 인터넷의 서버에 보내지 않는다.'),
 brk=True,level='chapter')

b.section('11.1  네트워크 센서의 위치',
 p('공격 단말(10.20.30.202)에서 web 서버(10.20.32.80)의 8080번으로 가는 요청은 다음 순서로 지난다.'),
 table(['순서','장비','하는 일','Wazuh에 오는 기록'],[
 ['1','fw(방화벽)','nftables로 연결을 허용하거나 막는다','110001 nftables'],
 ['2','ips(Suricata)','규칙과 맞는 패킷을 경보하거나 버린다','110002 · 110020, 86601'],
 ['3','web(ModSecurity)','웹 요청을 검사해 경고하거나 403으로 거절한다','110003 · 110020, 119670~119672'],
 ['4','web(Apache)','요청을 처리하고 접근 · 오류 로그를 남긴다','110007 · 110008, 31100번대']],[12,30,50,35]),
 fig('sensors','도식 11-2. 공격 단말에서 web 서버까지의 센서.'),
 p('Core는 센서 기록을 Wazuh에 두 가지로 보낸다. 하나는 xOC가 같은 모양으로 맞춘 이벤트(110000번대 규칙, location xoc-c1)이다. 다른 하나는 센서의 원본 로그(location xoc-native/…)이며 Wazuh의 기본 규칙(86601, 31164 등)이 읽는다. 그래서 요청 하나에 경보가 여러 건 붙는다.'),
 p('IPS를 먼저 본다. Core VM 터미널에서 ips 컨테이너의 셸로 들어간다.'),
 c('sudo docker exec -it \\\n  xoc-core-security-path-ips-1 /bin/bash','ips 컨테이너의 셸로 들어간다.','C01-02와 같은 형식이다. 컨테이너 이름만 다르다.','프롬프트가 root@(컨테이너 ID)로 바뀐다.',where=CORE),
 c('suricata -V\npgrep -af suricata','Suricata의 버전과 실행 옵션을 본다.','pgrep -a는 명령줄까지, -f는 명령줄 전체에서 찾는다. -q 0은 방화벽이 넘긴 0번 큐의 패킷을 받는다는 뜻이다.','버전과 명령줄 한 줄이 나온다.',where=IPS),
 code('This is Suricata version 8.0.3 RELEASE\n1 suricata -c /run/xoc-suricata.yaml -q 0 --runmode workers'),
 p('-q 0은 인라인(IPS) 방식이다. 커널이 패킷을 큐에 넣고 Suricata의 판정을 기다린다. Suricata가 버리면 패킷은 web 서버에 가지 않는다. -i(인터페이스를 읽기만 함)로 실행하면 IDS 방식이며 막지 못한다.'),
 c('cat /etc/xoc/probe.rules','Suricata가 쓰는 규칙을 본다.','cat은 파일 내용을 출력한다.','설명 한 줄과 drop 규칙 한 줄이 나온다.',where=IPS),
 code('# Harmless, deterministic inline-path probe. Not a general attack rules feed.\ndrop http any any -> 10.20.32.80 [8080,8443] (msg:"xOC inline verification marker"; flow:established,to_server; http.header; content:"X-Xoc-Probe|3a 20|ips-block"; nocase; sid:1000001; rev:2;)'),
 p('규칙은 하나이다. 요청 머리글에 X-Xoc-Probe: ips-block이 있으면 버린다(drop). |3a 20|은 콜론과 공백의 16진수 표기이다. 실습망이 IPS가 실제로 막는지 확인하려고 넣은 표식 규칙이다. 일반 공격 규칙은 없다. 그러니 SQL 삽입은 IPS를 그대로 지난다.'),
 c("nft list ruleset 2>/dev/null | grep -c 'queue to 0'",'Suricata에 넘기는 흐름 규칙의 수를 센다.','nft list ruleset은 nftables 규칙 전체를 출력한다. grep -c는 일치하는 줄 수를 센다. 2>/dev/null은 경고 문구를 버린다.','10이 나온다.',where=IPS),
 code('10'),
 p('열 줄은 다섯 흐름의 양방향이다. 공격자 대역 → web 8080, 점검 주소 10.20.30.20 → web 8443, 공격자 대역 → office-pc01 22, 업무망 → web 8080, office-pc01 ↔ 공격 단말 4444 · 8000이다. 이 밖의 연결은 Suricata가 보지 않는다. exit로 나온다.'),
 h('결과가 다를 때'),
 p('pgrep이 아무것도 출력하지 않으면 컨테이너 이름을 확인한다. 규칙 파일에 줄이 더 있으면 이 장의 결과와 경보 수가 달라질 수 있다.'))

b.section('11.2  요청 세 개',
 box('predict','같은 주소로 요청을 세 번 보낸다. 하나는 정상, 하나는 IPS 표식, 하나는 SQL 삽입이다. web 서버의 접근 로그에는 몇 번 남을까?'),
 p('공격 단말에서 보낸다. 세 요청 사이에 몇 초씩 두면 Discover에서 구분하기 쉽다.'),
 c('curl '+W+' http://10.20.32.80:8080/','정상 요청을 보낸다.','-s는 진행 표시를 끄고 -o /dev/null은 본문을 버린다. -w는 끝난 뒤 상태 코드와 걸린 시간(초)을 출력한다. --max-time 5는 5초 뒤 포기한다.','200이 나온다.',where=ATK),
 code('200 0.002280'),
 c('curl '+W+" \\\n  -H 'X-Xoc-Probe: ips-block' http://10.20.32.80:8080/",'IPS 표식 머리글을 붙여 보낸다.','-H는 요청 머리글을 더한다.','5초 뒤 000이 나온다.',where=ATK),
 code('000 5.003122'),
 p('000은 응답을 받지 못했다는 뜻이다. 연결은 됐지만 요청 패킷이 web 서버에 닿지 않아 5초를 기다리다 끝났다.'),
 c('curl '+W+' \\\n  "http://10.20.32.80:8080/?id=1%27%20OR%20%271%27=%271"','SQL 삽입 모양의 요청을 보낸다.',"주소의 %27은 작은따옴표, %20은 공백이다. 서버가 받는 값은 id=1' OR '1'='1이다.",'403이 나온다.',where=ATK),
 code('403 0.001816'),
 p('403은 web 서버가 요청을 받고 거절했다는 뜻이다. 걸린 시간이 0.002초이다. 응답은 왔다.'),
 h('결과가 다를 때'),
 p('첫 요청이 000이면 공격 단말에서 web 서버로 가는 경로를 1장 1.5로 확인한다. 세 번째가 200이면 따옴표가 바뀌지 않았는지 본다. 웹 터미널에서 붙여 넣을 때 %가 빠지면 다른 요청이 된다.'))

b.section('11.3  한 주소를 센서마다 찾기',
 p('먼저 IPS의 기록을 본다. C11-01로 ips 셸에 다시 들어간다. Suricata의 기록은 eve.json에 JSON 한 줄씩 쌓인다.'),
 c('grep -c 10.20.30.202 /var/log/suricata/eve.json','공격 단말 주소가 들어간 줄을 센다.','C11-04와 같은 grep -c이다.','1 이상이 나온다.',where=IPS),
 code('2'),
 p('이 eve.json은 경보만 남기도록 설정되어 있다. 정상 요청과 SQL 삽입은 규칙과 맞지 않아 줄이 없다. 책의 실행에서는 앞서 시험한 같은 요청 한 줄이 더 있어 2였다.'),
 c("grep 10.20.30.202 /var/log/suricata/eve.json | tail -n 1 |\n  grep -oE '\"(timestamp|src_ip|dest_port|action|signature)\":\"?[^,\"]*'",'마지막 줄에서 필요한 값만 뽑는다.','tail -n 1은 마지막 줄이다. grep -oE는 정규식과 맞는 부분만 한 줄씩 출력한다.','다섯 줄이 나오고 action은 blocked이다.',where=IPS),
 code('"timestamp":"2026-12-07T12:18:46.017624+0000\n"src_ip":"10.20.30.202\n"dest_port":8080\n"action":"blocked\n"signature":"xOC inline verification marker'),
 p('12:18:46(UTC)은 21:18:46(KST)이다. 두 번째 요청이다. exit로 나온다. 이제 Discover에서 세 요청의 기록을 모두 본다. 시간 범위는 21:18:20~21:19:15(KST)이다.'),
 p('출발지 주소의 필드 이름이 센서마다 다르다. 그래서 네 필드를 or로 묶는다.'),
 table(['기록','출발지 필드','예'],[
 ['xOC 이벤트(110000번대)','data.network.source.ip','110001 · 110007 · 110020'],
 ['Suricata 원본','data.src_ip','86601'],
 ['Apache 원본 로그','data.srcip','31164 · 30411'],
 ['ModSecurity JSON 감사','data.transaction.remote_address','119671 · 119672']],[38,47,42]),
 c(IPQ,'공격 단말 주소가 들어간 경보를 모두 찾는다.','필드:"값"은 그 필드가 값과 같은 문서를 고른다. or로 넷 중 하나라도 맞으면 고른다.','26건이 나온다.',where=DISC,prefix='Q'),
 screen('discover-ip-all','공격 단말 주소의 경보 26건.'),
 p('막대가 세 묶음이다. 21:18:39에 7건, 21:18:50에 4건, 21:19:06에 15건이다. Wazuh의 시각은 경보가 된 시각이라 요청보다 3~5초 늦다. 요청 시각은 data.timestamp에 있다. 세 묶음을 요청별로 나누면 다음과 같다.'),
 table(['요청(KST)','응답','fw','IPS','WAF','Apache'],[
 ['1 정상\n21:18:34','200','110001 accept','기록 없음','119671 경고(920350)','110007 200'],
 ['2 IPS 표식\n21:18:46','000','110001 accept','110020 · 86601\nblocked','기록 없음','기록 없음'],
 ['3 SQL 삽입\n21:19:03','403','110001 accept','기록 없음','119672 · 110020\n차단(942100)','110007 403\n31164 · 30411']],[24,12,22,24,24,21]),
 p('두 번째 요청은 Apache와 WAF에 기록이 없다. 패킷이 IPS에서 버려졌기 때문이다. web 서버만 보면 이 요청은 없었던 일이다. 세 번째 요청은 IPS를 그대로 지나 WAF에서 막혔다. WAF의 CRS 규칙 942100(SQL 삽입 탐지)이 점수를 올리고 949110이 점수가 기준을 넘어 거절했다. Apache는 403을 기록했다.'),
 p('첫 번째 정상 요청에도 WAF 경고(119671, 수준 5)가 있다. 920350은 Host 머리글이 도메인이 아니라 숫자 주소라는 경고이다. 요청은 통과했다. 경고와 차단은 다르다.'),
 c('rule.id:(110020 or 86601 or 119672 or 30411 or 31164)','차단과 공격 판정 경보만 남긴다.','rule.id:(a or b)는 여러 규칙 번호 중 하나를 고른다.','7건이 나온다.',where=DISC,prefix='Q'),
 screen('discover-block','차단 · 공격 판정 경보 7건.'),
 p('110020의 data.producer를 보면 suricata 한 건, modsecurity 두 건이다. 같은 규칙 번호라도 막은 장비가 다르다. 수준은 7 이하이다. 막힌 요청은 높은 수준의 경보가 되지 않는다.'),
 fig('trace','도식 11-3. 요청 세 개가 멈춘 곳.'),
 box('blind','IPS가 막은 요청은 web 서버의 어느 로그에도 없다. 호스트 기록만 보는 관제는 이 시도를 모른다. 반대로 IPS 규칙에 없는 공격(이 실습망에서는 SQL 삽입)은 IPS 기록에 없다. 한쪽 기록이 비어 있다고 일이 없었던 것은 아니다.'),
 h('결과가 다를 때'),
 p('26건보다 많으면 시간 범위가 넓은 것이다. Core가 스스로 점검하는 시각과 겹치면 10.20.30.10의 요청도 섞인다. 출발지 주소로 구분한다. data.src_ip 필드가 목록에 없으면 Discover의 인덱스 패턴 필드를 새로 고친다.'))

b.section('11.4  ATT&CK 태그 읽기',
 p('MITRE ATT&CK은 공격자의 목표(전술)와 방법(기법)을 번호로 정리한 분류이다. Wazuh 규칙에 기법 번호가 있으면 경보의 rule.mitre에 전술 · 기법이 붙는다. 세 번째 요청의 경보 두 건을 본다.'),
 c('rule.mitre.id:* and rule.id:(31164 or 30411)','SQL 삽입 요청에서 ATT&CK 태그가 붙은 경보를 본다.','필드:*는 그 필드가 있는 문서를 고른다.','2건이 나온다.',where=DISC,prefix='Q'),
 screen('discover-mitre','31164 · 30411의 ATT&CK 태그.'),
 table(['경보','수준','기법','전술','이 요청과 맞는가'],[
 ['31164 SQL injection attempt.','6','T1190','Initial Access','맞다. 외부에 공개된 웹을 노린 시도이다'],
 ['','','T1055 Process Injection','Defense Evasion, Privilege Escalation','아니다. 프로세스 주입의 증거가 없다'],
 ['30411 ModSecurity: Rejected a query','7','T1083 File and Directory Discovery','Discovery','아니다. 파일 탐색이 아니다']],[33,10,27,27,30]),
 p('태그는 규칙을 만든 사람이 붙인 분류이다. 그 규칙이 날 수 있는 여러 경우를 생각해 넓게 붙인다. 경보에 T1055가 있다고 프로세스 주입이 일어난 것이 아니다. 이 요청의 실제 증거는 Apache의 403 한 줄과 WAF의 942100이다. 보고서에는 증거로 확인한 기법만 적는다.'),
 p('하루 전체의 분포는 Wazuh의 MITRE ATT&CK 화면에서 본다. 메뉴에서 Threat intelligence → MITRE ATT&CK을 열고 시간 범위를 하루(2026-12-06 21:20 ~ 12-07 21:20)로 잡는다.'),
 screen('mitre-overview','MITRE ATT&CK 대시보드 · 하루.'),
 p('태그가 붙은 경보는 하루 670건이다. 전술은 Discovery 215, Execution 212, Command and Control 168, Defense Evasion 94 순이다. 대부분 앞 장 실습의 PowerShell 경보와 Core 내부 점검이 만든 30411(99건)이다. 전술 순위가 높다고 그 단계의 공격이 진행 중인 것이 아니다. 숫자보다 어떤 경보가 그 숫자를 만들었는지 먼저 본다.'),
 h('결과가 다를 때'),
 p('MITRE ATT&CK 메뉴가 없으면 Wazuh 대시보드의 왼쪽 메뉴를 펼쳐 Threat intelligence 아래를 본다. 실습 시간대가 다르면 전술 순위가 달라진다.'))

b.section('11.5  일일 고위험 경보',
 p('하루에 한 번, 수준 10 이상의 경보를 모두 본다. 수준 10 이상은 Wazuh 규칙이 "주의해서 볼 것"으로 정한 경보이다. 시간 범위는 하루(2026-12-06 21:20 ~ 12-07 21:20)이다.'),
 box('field','rule.level >= 10 같은 숫자 범위 검색은 Core의 Dashboard 앞 WAF가 막아 Search Error가 난다(1권 3.8, CRS 942220). 그래서 수준 값을 or로 나열한다. 이 차단도 30411 경보로 남는다.'),
 c(LV,'하루치 수준 10 이상 경보를 모두 찾는다.','rule.level:(10 or …)은 수준이 나열한 값 중 하나인 문서를 고른다.','474건이 나온다.',where=DISC,prefix='Q'),
 screen('discover-high-day','수준 10 이상 474건.'),
 p('왼쪽 필드 목록에서 rule.id를 누르면 상위 값이 보인다. 474건 중 420건이 80710 하나이다. Auditd: Device enables promiscuous mode.(수준 10), 네트워크 장치가 모든 패킷을 받는 모드로 바뀌었다는 기록이다.'),
 p('80710의 data.audit.dev는 qemu와 veth로 시작하는 이름이다. Core의 Windows 가상 PC와 컨테이너의 네트워크 장치이다. 한 번에 52건씩 여덟 번, 그리고 4건이 났다. 같은 시각에 Core 내부 주소(172.18.0.1)와 점검 주소(10.20.30.10)의 30411도 몰려 있다. Core가 실습망을 점검한 시각과 같다. Linux는 네트워크 장치를 브리지에 붙일 때 그 장치를 이 모드로 바꾼다.'),
 c(LV+' and not rule.id:80710','80710을 빼고 다시 본다.','not은 뒤 조건과 맞는 문서를 뺀다.','54건이 나온다.',where=DISC,prefix='Q'),
 screen('discover-high-day2','80710을 뺀 54건.'),
 p('54건을 규칙과 시각으로 나눈다. 같은 규칙이 일정한 간격으로 나면 계획된 동작일 가능성이 크다. 실습 시각과 맞으면 실습 기록이다.'),
 table(['규칙','건수','확인한 내용','분류'],[
 ['80710','420','qemu · veth 장치, 52건씩 묶음','Core 환경'],
 ['92058','21','매시 30분 svchost.exe → sdbinst.exe','Windows 계획 동작'],
 ['31151 · 31163','8 · 5','Core 내부 주소 172.18.0.1의 400, 독자 PC의 503','운영 트래픽'],
 ['92213 · 91809 · 92057 · 92900 · 92041 · 60179 · 62123','20','앞 장 실습 시각의 PowerShell · Defender · 그룹 변경','실습 기록'],
 ['5712 · 2502','1 · 1','10장 무차별 대입(10.20.30.202)','실습 기록']],[38,14,48,27]),
 p('474건이 다섯 줄이 된다. 다음은 각 줄에 담당 · 기한 · 다음 조치를 붙인다. 이것이 일일 관제 기록이다.'),
 table(['분류','담당','기한','다음 조치'],[
 ['Core 환경(80710)','실습망 관리자','이번 주','장치 이름 · 시각 조건으로 예외를 만들지 12장에서 정한다'],
 ['Windows 계획 동작(92058)','Windows 담당','이번 주','sdbinst.exe를 부르는 계획 작업 이름을 확인하고 예외 여부를 정한다'],
 ['운영 트래픽(31151 · 31163)','관제 담당','오늘','같은 시각의 Core 상태(점검 · 업데이트)와 맞춰 보고 닫는다'],
 ['실습 기록','관제 담당','오늘','장별 실습 노트의 시각 · 명령과 맞춰 닫는다'],
 ['남은 경보','관제 담당','즉시','없음. 생기면 사건으로 연다']],[30,22,17,58]),
 fig('daily','도식 11-4. 하루치 고위험 경보를 나누는 순서.'),
 box('blind','수준 10 이상만 보면 11.3의 요청 세 개는 하나도 없다. IPS · WAF가 막은 시도는 수준 7 이하이다. 일일 점검에는 수준 7의 access_denied 묶음(110020 · 119672)을 출발지별로 세는 일도 넣는다.'),
 h('결과가 다를 때'),
 p('80710이 없으면 그날 Core가 장치를 다시 붙이지 않은 것이다. 실습 시각이 다르면 실습 기록의 규칙과 건수가 달라진다. 분류 순서는 같다.'))

b.section('11.6  정리와 경보 한눈에',
 p('이 장은 실습 PC와 Core의 설정을 바꾸지 않았다. 요청 세 개는 파일을 남기지 않는다. ips 셸과 공격 단말에서 exit로 나온다.'),
 p('Discover의 시간 범위를 21:18:20~21:19:15(KST)로 잡고 Q11-02의 결과를 다시 본다. 이 장 실습의 경보는 다음과 같다.'),
 table(['시각(KST)','Wazuh','수준','내용'],[
 ['21:18:39','119671','5','요청 1 · WAF 경고 920350(통과)'],
 ['21:18:50','110020 · 86601','7 · 3','요청 2 · Suricata drop(sid 1000001)'],
 ['21:19:06','110020 × 2 · 119672','7','요청 3 · WAF 차단(942100 → 949110)'],
 ['21:19:06','31164','6','요청 3 · SQL injection attempt.(T1190 · T1055)'],
 ['21:19:06','30411','7','요청 3 · ModSecurity: Rejected a query(T1083)']],[22,30,14,61]),
 table(['점검 항목','확인'],[
 ['Suricata가 -q 0(인라인)으로 실행 중임을 확인했다',''],
 ['요청 2가 eve.json에 blocked로 남고 Apache 기록이 없음을 확인했다',''],
 ['요청 3이 WAF에서 403으로 막혔음을 확인했다',''],
 ['31164의 T1055가 증거와 맞지 않음을 설명할 수 있다',''],
 ['474건을 다섯 분류로 나누고 담당 · 기한을 적었다','']],[90,37]))

b.section('11장 정리',
 h('핵심 정리'),ul(
 '요청은 fw → IPS → WAF → 웹 서버 순서로 지나며 각 장비가 따로 기록한다.',
 'IPS가 버린 요청은 웹 서버에 기록이 없다. WAF가 막은 요청은 웹 서버가 403으로 기록한다.',
 '같은 출발지 주소라도 센서마다 필드 이름이 다르다. 네 필드를 함께 찾는다.',
 '이 실습망의 IPS는 표식 규칙 하나뿐이다. SQL 삽입은 WAF가 막았다.',
 'ATT&CK 태그는 규칙 작성자의 분류이다. 보고서에는 증거로 확인한 기법만 적는다.',
 '하루치 고위험 경보는 규칙 · 시각으로 묶어 원인을 나누고 담당 · 기한 · 다음 조치를 붙인다.'),
 h('확인 문제'),ol(
 'Apache 접근 로그에 공격 단말의 요청이 없다. 공격 단말은 요청을 보내지 않았는가?',
 'Suricata를 -i eth0으로 실행하도록 바꾸면 요청 2는 어떻게 되는가?',
 '같은 요청에 110020과 119672가 함께 있다. 둘은 무엇이 다른가?',
 '경보에 T1055 Process Injection이 붙었다. 보고서에 프로세스 주입이라고 적어도 되는가?',
 '하루 수준 10 이상 경보의 90%가 한 규칙이다. 그 규칙을 바로 꺼도 되는가?',
 '수준 10 이상 경보만 보는 일일 점검에서 놓치는 것은 무엇인가?'),
 h('확인 문제 해설'),ol(
 '알 수 없다. IPS가 버렸을 수 있다. 같은 시각의 IPS 기록(110020 · 86601, eve.json)과 방화벽 기록(110001)을 본다.',
 'IDS 방식이 되어 막지 못한다. 규칙이 drop이어도 경보만 남고 요청은 web 서버에 닿아 200이 나온다.',
 '110020은 xOC 이벤트에서 막은 장비를 알려 주는 규칙이다. 119672는 ModSecurity의 JSON 감사 기록에서 차단(intervention true)을 확인한 규칙이다. 같은 차단을 두 경로로 본 것이다.',
 '아니다. 태그는 규칙의 분류이다. 프로세스 주입은 호스트의 프로세스 기록으로 확인해야 한다. 이 요청의 증거는 403과 942100이다.',
 '아니다. 먼저 그 규칙이 왜 났는지(장치 · 시각 · 출발지) 확인한다. 원인이 환경이면 조건을 좁힌 예외를 만든다. 규칙을 끄면 진짜 사건도 사라진다.',
 '막힌 시도이다. IPS · WAF 차단은 수준 7 이하이다. 차단 경보를 출발지별로 세어 반복되는 주소를 본다.'),
 h('더 읽을거리'),
 p('Suricata의 인라인(NFQUEUE) 실행과 EVE 기록이다.'),
 link('Suricata 문서 · Setting up IPS/inline for Linux','https://docs.suricata.io/en/latest/setting-up-ipsinline-for-linux.html'),
 link('Suricata 문서 · EVE JSON Output','https://docs.suricata.io/en/latest/output/eve/eve-json-output.html'),
 p('Wazuh의 ATT&CK 연결과 대시보드이다.'),
 link('Wazuh 문서 · MITRE ATT&CK framework','https://documentation.wazuh.com/current/user-manual/ruleset/mitre.html'),
 p('ATT&CK 기법 설명이다.'),
 link('MITRE ATT&CK · T1190 Exploit Public-Facing Application','https://attack.mitre.org/techniques/T1190/'))

b.section('11장 참고 자료',
 h('[1] xOC Range Core 릴리스'),
 p('이 장의 실측에 쓴 Core 릴리스이다. 11장을 위해 Core를 바꾸지 않았다. 표식 규칙(/etc/xoc/probe.rules)과 센서 수집은 Core에 들어 있다.'),
 link('xOC Range Core 릴리스 · '+RELEASE,'https://github.com/mrgrit/hack_ir_release/releases'),
 h('[2] Wazuh 규칙'),
 p('110000번대는 /var/ossec/etc/xoc-rules/xoc-c1.xml, 119670~119672는 xoc-native.xml, 86601은 0475-suricata_rules.xml, 31164는 0245-web_rules.xml, 30411은 0250-apache_rules.xml, 80710은 0365-auditd_rules.xml이다.'))

if __name__=='__main__':
    b.save()
