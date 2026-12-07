"""REV02 chapter 12 (book 2): pivoting and aggregating long-term logs. Every output quoted here was measured on the
xoc-core VM (192.168.0.37, release xocrange-core-20261207-619ddfd, 2026-12-07 22:30~23:20 KST) with read-only Discover and
Dev Tools requests. Measurements are in editorial/rev02/chapter12-measure.md, the plan in chapter12-plan.md."""
from rev02_common import *
b=Chapter(12,'장기 로그의 피벗과 집계');c=b.command
fig=lambda name,cap:image(f'assets/figures/rev02/chapter12/{name}.png',cap)
from chapter12_screens import screen, ref
from chapter12_requests import FIELDCAPS, COUNT, TERMS, ALLTERMS, HOURS, BRUTE
RELEASE='xocrange-core-20261207-619ddfd'
DISC='독자 PC · Discover';DEV='독자 PC · Dev Tools 콘솔'
IPQ='data.network.source.ip:"10.20.30.202" or data.src_ip:"10.20.30.202" or\n  data.srcip:"10.20.30.202" or data.transaction.remote_address:"10.20.30.202"'

b.section('12장  장기 로그의 피벗과 집계',
 p('지금까지는 실습 직후의 몇 분을 봤다. 실제 조사는 며칠 · 몇 주의 기록에서 시작한다. 경보는 수백만 건이고, 한 출발지의 흔적은 그 안에 흩어져 있다.'),
 p('이 장은 Core에 쌓인 열흘치 경보에서 공격 단말 한 대의 기록을 찾는다. 주소로 찾고, 주소가 바뀌는 곳에서는 계정과 이름으로 다음 기록을 찾는다(피벗). 그리고 Dev Tools로 그 기록을 규칙과 시간별로 센다(집계).'),
 h('학습 목표'),ul('조사 기간과 전체 건수(모집단)를 먼저 고정한다.','한 주소를 센서별 네 필드로 찾고 Discover와 Dev Tools의 건수를 맞춘다.','주소가 바뀌는 곳에서 계정 · 시각 · 이름으로 피벗한다.','terms · cardinality · date_histogram의 결과와 한계(size, sum_other_doc_count)를 읽는다.','시간대(Asia/Seoul)를 정해 시간 분포와 간격을 계산한다.'),
 fig('roadmap','도식 12-1. 12장 학습 순서.'),
 h('준비와 완료 기준'),
 table(['항목','내용'],[
 ['실행 위치','독자 PC의 Discover와 Dev Tools 콘솔(Wazuh Dashboard)'],
 ['선행 조건','11장을 마쳤다. 1~11장 실습의 경보가 Core에 남아 있다. Core가 '+RELEASE+' 이상이다.'],
 ['소요 시간','약 50분'],
 ['완료 기준','12.6의 점검표를 모두 확인한다.'],
 ['결과가 다를 때','각 절의 "결과가 다를 때"와 부록 B를 따른다.']],[29,98]),
 box('field','이 장은 읽기만 한다. Dev Tools의 요청은 모두 GET이다. PUT · POST · DELETE 요청은 인덱스와 설정을 바꿀 수 있으니 보내지 않는다.'),
 brk=True,level='chapter')

b.section('12.1  기간과 모집단',
 p('집계는 "어떤 문서를 셌는가"가 정해져야 의미가 있다. 먼저 기간을 고정하고 그 기간의 전체 건수를 적는다. 이 장의 기간은 2026-11-28 00:00 ~ 2026-12-07 22:00(KST)이다. Discover의 시간 선택에서 Absolute로 시작과 끝을 넣는다.'),
 p('검색창은 비운다. 검색 조건이 없으면 시간 범위 안의 모든 문서를 고른다. 열 목록에 agent.name, rule.id, rule.description을 더한다.'),
 screen('discover-all','열흘 기간의 전체 경보 2,684,294건.'),
 p('막대를 보면 11-30 ~ 12-04에 경보가 없다. 그 기간에 Core가 꺼져 있었다. 경보가 없는 날은 일이 없었던 날이 아니라 수집하지 않은 날이다. 10장에서 본 수집 장애와 같다. 날짜별 건수는 다음과 같다.'),
 table(['날짜(KST)','경보','비고'],[
 ['11-28 · 11-29','20,756 · 39,807','Core 설치 직후'],
 ['11-30 ~ 12-04','0','Core 꺼짐(수집 없음)'],
 ['12-05','307,512','2권 실습 준비'],
 ['12-06 · 12-07','1,156,659 · 1,159,560','1~11장 실습']],[30,45,52]),
 p('건수의 99.9%는 xoc-manager(Core가 보낸 센서 기록)이다. office-win01은 2,413건, office-pc01은 64건이다. 모집단이 크고 한쪽으로 치우쳐 있다. 이 사실을 적어 두어야 뒤의 비율을 바르게 읽는다.'),
 p('다음은 Dev Tools이다. 메뉴에서 Management → Dev Tools를 연다. 왼쪽 창에 요청을 쓰고 ▷(Send request)를 누르면 오른쪽 창에 응답이 나온다. 집계 전에 필드의 자료형을 확인한다.'),
 c(FIELDCAPS,'세 필드의 자료형을 본다.','_field_caps는 필드가 어떤 자료형이며 검색 · 집계가 되는지 알려 준다. fields=에 쉼표로 필드를 나열한다.','timestamp는 date, rule.level은 long, data.srcip는 keyword이다.',where=DEV,prefix='D'),
 screen('devtools-fieldcaps','_field_caps 응답.'),
 p('indices에 인덱스 세 개(wazuh-alerts-4.x-2026.12.05 · 06 · 07)가 있다. 11-28 · 11-29의 경보도 12.05 인덱스에 들어 있다. 인덱스 이름의 날짜는 색인한 날이지 경보 시각이 아니다. 기간은 인덱스 이름이 아니라 timestamp로 정한다.'),
 p('keyword는 값 전체를 하나로 비교하는 문자열이고, 집계(aggregatable: true)가 된다. 주소 필드가 keyword이니 "10.20.30.202"와 정확히 같은 값만 찾는다. 10.20.30.20은 맞지 않는다.'),
 h('결과가 다를 때'),
 p('건수가 다르면 시간 범위를 먼저 본다. Discover의 시간은 브라우저 시간대(KST)로 보인다. Dev Tools 요청의 시각은 +09:00을 붙여 같은 기간으로 맞춘다. 실습을 더 한 뒤라면 12-07의 건수가 늘어난다.'))

b.section('12.2  한 주소를 열흘치에서 찾기',
 box('predict','공격 단말(10.20.30.202)은 1~11장에서 무엇을 했는가? 열흘치 경보에서 찾으면 몇 건일까?'),
 p('11장에서 본 대로 출발지 주소의 필드 이름은 센서마다 다르다. 네 필드를 or로 묶어 Discover에서 찾는다.'),
 c(IPQ,'공격 단말 주소가 들어간 경보를 모두 찾는다.','11장 Q11-01과 같은 검색이다. 기간만 열흘로 넓혔다.','152건이 나온다.',where=DISC,prefix='Q'),
 screen('discover-ip','공격 단말 주소의 경보 152건.'),
 p('막대는 12-06과 12-07에만 있다. 2,684,294건 중 152건, 0.006%이다. 전체를 훑어서는 찾을 수 없는 양이다. 같은 검색을 Dev Tools로 보낸다.'),
 c(COUNT,'같은 조건의 건수만 센다.','_count는 문서를 돌려주지 않고 건수만 센다. bool.filter 안의 조건은 모두 맞아야 한다. range는 기간, multi_match는 한 값을 여러 필드에서 찾는다.','count가 152이다.',where=DEV,prefix='D'),
 screen('devtools-count','_count 응답 152.'),
 p('Discover와 Dev Tools의 건수가 같다. 두 도구가 같은 문서를 보고 있다는 확인이다. 건수가 다르면 기간이나 필드 이름이 다른 것이다. 집계를 하기 전에 이 확인부터 한다.'),
 h('결과가 다를 때'),
 p('_count가 0이면 multi_match의 fields 철자를 본다. "lt"를 "lte"로 쓰면 22:00:00.000의 경보가 하나 더 들어갈 수 있다. 이 장은 끝 시각을 넣지 않는다(lt).'))

b.section('12.3  주소가 없는 기록으로 피벗',
 p('152건에는 Windows 기록이 없다. 그런데 2장에서 공격 단말은 Windows에 원격 데스크톱 암호를 넣었다. Windows가 본 주소는 공격 단말이 아니라 터널 출구 office-pc01(10.20.70.21)이었다. 주소 하나로는 이 기록에 닿지 않는다. 주소가 바뀌는 곳에서 다른 값으로 다음 기록을 찾는다. 이것이 피벗이다.'),
 p('첫 단계는 공격 단말이 들어간 곳이다. 152건 중 office-pc01의 기록만 남긴다.'),
 c('agent.name:"office-pc01" and data.srcip:"10.20.30.202"','office-pc01이 본 공격 단말의 기록을 찾는다.','and는 두 조건이 모두 맞아야 고른다.','14건이 나온다.',where=DISC,prefix='Q'),
 screen('discover-pc01','office-pc01의 공격 단말 기록 14건.'),
 p('위의 10건은 10장의 무차별 대입(5710 · 5712, 사용자 book2_nouser)이다. 아래로 내리면 12-06 17:14와 17:42에 5715가 있다. sshd: authentication success. data.dstuser는 student이다. 원문은 다음과 같다.'),
 code('Accepted password for student from 10.20.30.202 port 51290 ssh2'),
 p('공격 단말이 student 계정으로 office-pc01에 SSH 접속했다. 2장의 터널이다. 이제 터널 출구 주소로 Windows 기록을 찾는다. Windows 기록의 주소 필드는 data.win.eventdata.ipAddress이다.'),
 c('data.win.eventdata.ipAddress:"10.20.70.21"','터널 출구 주소로 Windows 기록을 찾는다.','Windows 보안 이벤트의 IpAddress 값이다. 앞의 네 필드에는 없다.','14건이 나온다.',where=DISC,prefix='Q'),
 screen('discover-win','터널 출구 주소의 Windows 기록 14건.'),
 p('17:15 ~ 17:47 사이 14건이다. 5715 다음 1분 뒤부터 시작한다. 13건의 workstationName이 attacker, 1건(17:47:27, 유형 10)이 OFFICE-WIN01이다. 대상 계정은 victim 11건, 없는 계정 3건이다. 2장의 실습과 맞다.'),
 fig('pivot','도식 12-2. 공격 단말에서 Windows 기록까지의 피벗.'),
 table(['단계','찾은 값','다음에 쓴 값','근거'],[
 ['1','10.20.30.202(네 필드) 152건','agent.name office-pc01','같은 출발지'],
 ['2','5715 student 17:14','10.20.70.21(터널 출구)','시각 · 계정'],
 ['3','ipAddress 10.20.70.21 14건','workstationName attacker','17:15부터 시작'],
 ['4','attacker 13건(4625 12 · 4624 1)','—','2장 실습 기록']],[12,45,38,32]),
 box('blind','주소로 찾은 152건이 공격 단말의 전부가 아니다. 터널 · 프록시 · NAT를 지나면 주소가 바뀐다. 바뀐 주소로 다시 찾을 때는 시각과 계정이 앞 단계와 맞는지 확인한다. 같은 주소의 다른 사용자 기록을 섞지 않기 위해서이다.'),
 h('결과가 다를 때'),
 p('5715가 보이지 않으면 결과를 아래로 내린다. 14건 중 아래쪽 4건이 12-06의 기록이다. Windows 기록이 0건이면 2장 실습을 하지 않은 것이다. 그때는 표의 1단계까지만 한다.'))

b.section('12.4  Dev Tools로 세기',
 p('Discover는 문서를 보여 준다. 무엇이 몇 건인지 세려면 집계(aggregation)를 쓴다. 집계는 검색 조건으로 고른 문서를 다시 묶어 센다.'),
 fig('aggs','도식 12-3. 필터와 집계.'),
 c(TERMS,'공격 단말 기록을 규칙별로 세고 규칙 종류의 수를 센다.','"size": 0은 문서를 돌려주지 않는다. terms는 필드 값별 건수를 많은 순으로 size개 돌려준다. cardinality는 서로 다른 값의 수를 센다.','규칙 10개의 건수와 rule_count 17이 나온다.',where=DEV,prefix='D'),
 screen('devtools-terms','terms · cardinality 응답.'),
 table(['응답 값','값','뜻'],[
 ['buckets','110001 53 · 110005 21 · 110003 15 · …','상위 10개 규칙과 건수'],
 ['sum_other_doc_count','10','상위 10개에 들지 못한 문서 수'],
 ['doc_count_error_upper_bound','0','건수 오차의 상한'],
 ['rule_count','17','규칙 종류의 수(근삿값)']],[38,45,44]),
 p('규칙은 17종인데 버킷은 10개이다. 나머지 7종, 10건(31164 2 · 5715 2 · 86601 2 · 31508 · 5503 · 5712 · 5762)은 sum_other_doc_count에만 숫자로 남는다. 버킷 합계 142에 10을 더해야 152가 된다. 5712(수준 10)와 5715(로그인 성공)는 이 10건 안에 있다. 상위 10개만 보고 보고서를 쓰면 가장 중요한 두 규칙을 놓친다. "size": 20으로 다시 보내면 17개가 모두 나온다.'),
 p('cardinality는 정확한 수가 아니라 근삿값이다. 값의 종류가 수천 개를 넘으면 조금 틀릴 수 있다. 17종처럼 적을 때는 정확하다.'),
 p('모집단 전체로 같은 집계를 하면 차이가 커진다.'),
 c(ALLTERMS,'기간 전체의 상위 규칙 다섯 개를 본다.','"track_total_hits": true는 전체 건수를 끝까지 센다. 없으면 10000에서 멈추고 relation이 gte가 된다.','total 2,684,294와 규칙 다섯 개가 나온다.',where=DEV,prefix='D'),
 screen('devtools-all-terms','기간 전체의 terms 응답.'),
 p('상위 다섯 규칙이 2,067,377건이다. sum_other_doc_count는 616,917, doc_count_error_upper_bound는 340이다. 인덱스가 여러 조각(샤드)으로 나뉘어 있어 각 조각의 상위 값만 모아 합친다. 그래서 건수가 최대 340건까지 적게 셌을 수 있다는 뜻이다. 순위가 비슷한 규칙을 비교할 때는 size를 늘리거나 그 규칙만 _count로 따로 센다.'),
 table(['규칙','건수','설명'],[
 ['110005','878,943','xOC sysmon(Core 내부 프로세스 · 연결)'],
 ['111201','520,564','Linux Sysmon process creation: /usr/bin/docker'],
 ['111203','357,801','Linux Sysmon network connection: haproxy'],
 ['110003','155,261','xOC modsecurity: http-request'],
 ['110007','154,808','xOC apache-access: http-request']],[18,25,84]),
 p('모두 수준 3이고 Core 내부 동작이다. 열흘치 경보의 대부분은 실습망이 스스로 돌아가며 남긴 기록이다. 건수가 많은 규칙이 중요한 규칙은 아니다.'),
 h('결과가 다를 때'),
 p('응답 위에 400과 parsing_exception이 나오면 괄호 · 쉼표를 본다. 콘솔은 요청 한 개를 GET 줄부터 빈 줄 전까지로 읽는다. 요청 사이에 빈 줄을 둔다.'))

b.section('12.5  시간으로 나누기',
 p('같은 152건을 1시간 단위로 나눈다. 시간 단위 집계는 시간대가 중요하다. 정하지 않으면 UTC로 나뉜다. 한국 업무 시간으로 읽으려면 Asia/Seoul을 쓴다.'),
 c(HOURS,'공격 단말 기록을 1시간씩 센다.','date_histogram은 날짜 필드를 일정 간격으로 나눈다. fixed_interval은 간격, time_zone은 묶음의 기준 시간대, min_doc_count 1은 0건인 묶음을 뺀다.','묶음 네 개가 나온다.',where=DEV,prefix='D'),
 screen('devtools-hours','1시간 묶음 응답.'),
 table(['묶음(KST)','건수','주요 규칙','실습'],[
 ['12-06(일) 15시','6','110020 6','WAF 차단(실습 준비)'],
 ['12-06(일) 17시','10','5715 2 · 5762 · 110005 · 110001','2장 터널'],
 ['12-07(월) 05시','60','110001 42 · 5710 9 · 5712','10장 무차별 대입'],
 ['12-07(월) 21시','76','110003 · 110008 · 110020 …','11장 요청 세 개']],[28,12,52,35]),
 p('업무 외 시간을 "주말, 또는 평일 09시 이전 · 18시 이후"로 정하면 152건 모두 업무 외이다. 비율은 152/152 = 100%이다. time_zone을 빼면 05시 묶음이 전날 20시(UTC)로 나뉜다. 업무 외 판정이 같은 결과여도 요일이 바뀔 수 있다. 시간대는 계산 전에 적는다. 지정 휴일은 따로 달력이 필요하다.'),
 p('마지막으로 10장 무차별 대입의 간격을 본다. 문서를 시각 순서로 꺼낸다.'),
 c(BRUTE,'5710 · 5712 문서를 시각 순서로 본다.','sort는 정렬, _source는 응답에 넣을 필드만 고른다. terms(쿼리)는 값 목록 중 하나와 같은 문서를 고른다.','10건이 시각 순서로 나온다.',where=DEV,prefix='D'),
 screen('devtools-brute','5710 · 5712 문서 응답.'),
 table(['시각(KST)','규칙','앞 문서와의 간격(초)'],[
 ['05:41:48.856 · .898 · .898','5710 × 3','— · 0 · 0'],
 ['05:41:52.857 · 56.858 · 58.858','5710 × 3','4 · 4 · 2'],
 ['05:42:00.858','5710','2'],
 ['05:42:02.859','5712(수준 10)','2'],
 ['05:42:06.859 · .900','5710 × 2','4 · 0']],[48,30,49]),
 p('18초 동안 10건, 간격은 0 · 2 · 4초이다. 사람이 손으로 치는 속도가 아니다. 그러나 간격만으로 도구나 의도를 단정하지 않는다. 10장에서 실행한 명령이 근거이다. 간격은 "같은 출발지의 반복"을 찾는 실마리로 쓴다.'),
 h('결과가 다를 때'),
 p('묶음의 시각이 9시간 다르면 time_zone이 빠진 것이다. _source의 timestamp는 UTC(+0000)로 나온다. 표의 KST는 9시간을 더한 값이다.'))

b.section('12.6  정리와 기록 한 장',
 p('이 장은 읽기만 했다. Core와 실습 PC의 설정은 바뀌지 않았다. Dev Tools에 쓴 요청은 콘솔의 History에 남는다. 조사가 끝나면 기간 · 조건 · 결과를 한 장으로 남긴다.'),
 table(['항목','내용'],[
 ['기간','2026-11-28 00:00 ~ 2026-12-07 22:00(KST), 11-30 ~ 12-04 수집 없음'],
 ['모집단','2,684,294건, 규칙 132종, 에이전트 3'],
 ['조건','출발지 네 필드 = 10.20.30.202'],
 ['결과','152건, 규칙 17종, 수준 10 한 건(5712)'],
 ['피벗','office-pc01 student(5715) → 10.20.70.21 → attacker 13건'],
 ['시간','4묶음, 모두 업무 외(Asia/Seoul)'],
 ['누락','terms size 10의 나머지 10건(5712 · 5715 포함). Core 꺼진 5일']],[25,102]),
 table(['점검 항목','확인'],[
 ['기간과 모집단 건수를 적었다',''],
 ['Discover와 _count의 건수가 같음을 확인했다',''],
 ['5715에서 Windows 기록까지 피벗했다',''],
 ['sum_other_doc_count에 든 규칙을 찾았다',''],
 ['time_zone을 정하고 시간 묶음을 읽었다','']],[90,37]))

b.section('12장 정리',
 h('핵심 정리'),ul(
 '집계 전에 기간과 모집단(전체 건수)을 고정한다. 경보가 없는 기간은 수집 장애일 수 있다.',
 '같은 조건을 Discover와 Dev Tools(_count)로 세어 건수를 맞춘다.',
 '주소가 바뀌는 곳(터널 · 프록시)에서는 계정 · 시각 · 이름으로 피벗한다.',
 'terms는 상위 size개만 돌려준다. sum_other_doc_count와 doc_count_error_upper_bound를 함께 적는다.',
 'cardinality는 근삿값이다. track_total_hits 없이는 전체 건수가 10000에서 멈춘다.',
 '시간 집계는 time_zone을 정한다. 간격은 반복의 실마리이지 의도의 증거가 아니다.'),
 h('확인 문제'),ol(
 '열흘 기간 중 닷새의 경보가 0건이다. 그 닷새 동안 공격이 없었다고 써도 되는가?',
 'Discover는 152건, _count는 150건이다. 무엇부터 확인하는가?',
 '공격 단말 주소로 찾은 기록에 Windows 기록이 없다. 공격 단말은 Windows에 접근하지 않았는가?',
 'terms size 10의 결과에 수준 10 경보가 없다. 이 주소에는 수준 10 경보가 없는가?',
 'hits.total이 10000, relation이 gte이다. 문서는 10000건인가?',
 '1시간 묶음의 시각이 한국 시각과 9시간 다르다. 무엇이 빠졌는가?'),
 h('확인 문제 해설'),ol(
 '아니다. 경보가 0건이면 먼저 수집이 됐는지 본다. 이 장의 닷새는 Core가 꺼져 있던 기간이다. 보고서에 수집 없음으로 적는다.',
 '기간(시작 · 끝, lt · lte, 시간대)과 필드 이름을 본다. 두 도구의 조건이 같아야 건수가 같다.',
 '알 수 없다. 터널을 지나면 Windows가 보는 주소가 바뀐다. office-pc01의 로그인 기록(5715)과 시각을 이어 Windows의 ipAddress · workstationName으로 다시 찾는다.',
 '알 수 없다. sum_other_doc_count가 0이 아니면 나머지 규칙이 있다. size를 늘리거나 rule.level로 따로 센다. 이 장에서는 5712가 나머지 10건에 있었다.',
 '아니다. 10000 이상이라는 뜻이다. "track_total_hits": true를 넣으면 끝까지 센다.',
 'date_histogram의 time_zone이다. 없으면 UTC로 묶는다.'),
 h('더 읽을거리'),
 p('집계의 종류와 응답 필드이다.'),
 link('OpenSearch 문서 · Bucket aggregations(terms)','https://docs.opensearch.org/latest/aggregations/bucket/terms/'),
 link('OpenSearch 문서 · Cardinality','https://docs.opensearch.org/latest/aggregations/metric/cardinality/'),
 link('OpenSearch 문서 · Date histogram','https://docs.opensearch.org/latest/aggregations/bucket/date-histogram/'),
 p('Dashboard의 Dev Tools 콘솔이다.'),
 link('OpenSearch 문서 · Dev Tools','https://docs.opensearch.org/latest/dashboards/dev-tools/index-dev/'))

b.section('12장 참고 자료',
 h('[1] xOC Range Core 릴리스'),
 p('이 장의 실측에 쓴 Core 릴리스이다. 12장을 위해 Core를 바꾸지 않았다. 열흘치 경보는 1~11장 실습과 Core의 운영 기록이다.'),
 link('xOC Range Core 릴리스 · '+RELEASE,'https://github.com/mrgrit/hack_ir_release/releases'),
 h('[2] 요청 원문과 응답'),
 p('D12-01~06의 요청 원문은 tools/rev02/chapter12_requests.py, 응답은 examples/rev02/chapter12/devtools-*.txt에 있다. 측정 기록은 editorial/rev02/chapter12-measure.md이다.'))

if __name__=='__main__':
    b.save()
