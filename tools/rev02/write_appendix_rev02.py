"""REV02 appendix (book 2): fields, searches and checklists for the xOC Range Core environment. Values come from the
REV02 chapters 1~13 and from two read-only Dev Tools requests on the xoc-core VM (192.168.0.37, release
xocrange-core-20261207-b4928f3, 2026-12-08 KST). Measurements are in editorial/rev02/appendix-measure.md."""
import json
from rev02_common import *
from rev02_common import ROOT, CORE_COMMIT
from appendix_requests import ADDR, EVENTS

RELEASE = 'xocrange-core-20261207-b4928f3'
DEV = '독자 PC · Dev Tools 콘솔'
SHOTS = ['devtools-event-ids', 'devtools-address-fields']


def screen(name, caption, width=127):
    return image(f'assets/screens/rev02/appendix/{name}.png', f'화면 A-{SHOTS.index(name) + 1}. {caption}', width,
                 role='screenshot')


def fig(name, cap):
    return image(f'assets/figures/rev02/appendix/{name}.png', cap)


class Appendix(Chapter):
    def command(self, text, purpose, syntax, result, where=DEV, prefix='D'):
        self.counts[prefix] = self.counts.get(prefix, 0) + 1
        item = {'type': 'command', 'id': f'{prefix}A-{self.counts[prefix]:02}', 'where': where, 'text': text,
                'purpose': purpose, 'syntax': syntax, 'result': result}
        self.inputs.append(item)
        return item

    def save(self):
        out = ROOT / 'manuscript/REV02'
        ex = ROOT / 'examples/rev02/appendix'
        ex.mkdir(parents=True, exist_ok=True)
        data = {'title': self.title, 'series': '해킹·침해대응 실무 with Wazuh · 2권', 'revision': 'REV02',
                'baseline': CORE_COMMIT, 'pages': self.pages}
        (out / 'volume02-appendix.json').write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', 'utf8')
        for item in self.inputs:
            (ex / (item['id'] + '.txt')).write_text(item['text'] + '\n', 'utf8')
        lines = [f"- `{b['id']}.txt` — {b['where']} — {b['purpose']}" for b in self.inputs]
        lines.append('- `investigation-template.md` — 조사 기록 양식(부록 G)')
        lines.append('- `devtools-*.txt` — DA-01 · DA-02의 응답 원문(2026-12-08 실측)')
        (ex / 'README.md').write_text('# 부록 복사용 입력\n\n입력 위치와 선행 조건은 같은 번호의 본문을 따른다. 여러 요청을 일괄 실행하지 않는다.\n\n'
                                      + '\n'.join(lines) + '\n', 'utf8')
        print(f'Appendix: {len(self.pages)} sections, {len(self.inputs)} input blocks')


b = Appendix(0, '부록  필드 · 검색 · 점검표')
c = b.command

b.section('부록  필드 · 검색 · 점검표',
 p('이 부록은 1~13장에서 쓴 필드 · 검색 · 경로 · 점검 항목을 한곳에 모은 참고표이다. 장을 다시 볼 때 어느 장의 어느 입력을 보면 되는지 찾는 데 쓴다. 명령을 일괄 실행하는 목록이 아니다. 각 입력은 해당 장의 선행 조건과 함께 실행한다.'),
 p('표의 값은 이 책의 실행 환경(Core 192.168.0.37)에서 실측한 값이다. 주소 · 기록 번호 · 시각은 독자의 환경에서 다르다. 자기 기록에서 읽은 값으로 바꾼다.'),
 h('장별 조사 대상'),
 table(['장', '조사 대상', '주요 규칙(rule.id)', '입력'], [
  ['1', 'Windows 수집 준비 · 원본과 경보 대조', '62154', 'C01 · Q01'],
  ['2', '로그온 실패 · 잠금 · RDP', '60122 · 60204 · 60115 · 92657 · 92653', 'C02 · Q02'],
  ['3', '자격 증명 · 계정 · 감사 정책', '60106 · 60110 · 60112 · 92213', 'C03 · Q03'],
  ['4', '서비스 · 예약 작업 · Run 키', '61138 · 60228 · 92302 · 92307', 'C04 · Q04'],
  ['5', 'PowerShell · 정상 프로그램 악용', '92057 · 91837 · 91809 · 92073', 'C05 · Q05'],
  ['6', 'LSASS 접근 · 외부 통신 · DNS', '91815 · 119671', 'C06 · Q06'],
  ['7', '로그 삭제 · Defender', '63103 · 63104 · 62123 · 62124 · 62154', 'C07 · Q07'],
  ['8', '보안 설정 점검(SCA)', '19007 · 19010 · 19011 · 67027', 'C08 · Q08'],
  ['9', '파일 판정(rootcheck · FIM)', '513 · 554 · 553', 'C09 · Q09'],
  ['10', '수집 장애 · 자동 대응', '506 · 503 · 504 · 5712 · 5758', 'C10 · Q10'],
  ['11', '네트워크 경보 · 일일 관제', '110020 · 86601 · 119672 · 30411 · 31164', 'C11 · Q11'],
  ['12', '장기 로그의 피벗과 집계', '5715 · 60122 · 5712', 'Q12 · D12'],
  ['13', '시간 흐름과 위험도', '31115 · 92058 · 19007', 'Q13 · D13']], [10, 47, 48, 22]),
 p('C는 셸 · PowerShell 명령, Q는 Discover의 DQL, D는 Dev Tools 요청이다. 번호는 장 번호와 순서이다(C02-05는 2장의 다섯 번째 명령). 부록의 요청은 DA-01 · DA-02이다.'),
 box('field', '이 부록의 Dev Tools 요청 두 개는 GET이다. 읽기만 한다. Core와 실습 PC의 설정을 바꾸지 않는다.'),
 brk=True, level='chapter')

b.section('A  실행 위치와 주소',
 p('명령마다 실행 위치가 붙어 있다. 같은 명령도 위치가 다르면 결과가 다르다. 본문의 실행 위치 이름과 실제 대상은 다음과 같다.'),
 table(['실행 위치', '대상과 들어가는 방법'], [
  ['독자 PC · Discover / Dev Tools 콘솔', '브라우저로 https://192.168.0.37/siem/ (Wazuh Dashboard)'],
  ['Core VM · ccc 터미널', 'Core VM에 SSH 또는 콘솔로 로그인한 셸'],
  ['siem 컨테이너 · 셸', 'Core VM에서 sudo docker exec -it xoc-core-security-path-siem-1 /bin/bash (C01-02)'],
  ['ips 컨테이너 · 셸', 'Core VM에서 xoc-core-security-path-ips-1에 들어간다(11장)'],
  ['office-pc01 컨테이너 · 셸', 'Core VM에서 xoc-core-security-path-office-pc-1에 들어간다(10장)'],
  ['Windows 실습 PC · 관리자 PowerShell', 'office-win01 화면의 관리자 PowerShell(1장에서 설치)'],
  ['공격 단말 · student 셸', 'Core 콘솔의 공격 단말(xoc-core-security-path-attacker-1)']], [52, 75]),
 h('실습망 주소'),
 table(['주소', '대상', '처음 나온 장'], [
  ['192.168.0.37', 'Core VM(Dashboard · Core 콘솔)', '1'],
  ['10.20.30.202', '공격 단말', '2'],
  ['10.20.30.21', 'Core 콘솔의 웹 터미널', '13'],
  ['10.20.30.1:2222', 'office-pc01 SSH 입구(10.20.70.21:22로 전달)', '2'],
  ['10.20.70.21', 'office-pc01(SSH 터널 출구)', '2'],
  ['10.20.70.10', 'office-win01(게스트 내부 172.30.70.2)', '2'],
  ['10.20.32.80:8080', 'web 서버', '5'],
  ['10.20.30.10 · 10.20.30.20 · 192.0.2.10', 'Core 설치 · 통제 점검 주소', '13'],
  ['172.18.0.1', 'Core 내부 컨테이너망 게이트웨이', '13']], [52, 58, 17]),
 p('SSH 입구는 주소를 바꾸어 전달한다. 공격 단말이 10.20.30.1:2222로 접속해도 office-pc01의 auth.log에는 출발지 10.20.30.202가 남는다. office-win01에서 본 RDP의 출발지는 터널 출구 10.20.70.21이다(2장). 같은 공격 단말이 기록마다 다른 주소로 남는다.'),
 box('blind', '13장에서 192.168.0.143은 이 책의 측정 환경에서 Dashboard를 연 관리 PC였다. 독자 환경에서는 자신의 PC 주소가 같은 자리에 나온다. 이 주소를 공격 출발지로 판단하지 않는다.'))

b.section('B  이벤트 번호와 식별자',
 p('한 건의 기록을 다시 찾으려면 식별자를 함께 적는다. 이벤트 번호 하나로는 부족하다. 채널이 다르면 같은 번호가 다른 사건이다.'),
 table(['필드', '뜻'], [
  ['data.win.system.channel', 'Windows 채널(Security · System · Sysmon/Operational …)'],
  ['data.win.system.eventID', '채널 안의 사건 종류'],
  ['data.win.system.eventRecordID', '그 컴퓨터 · 채널의 기록 번호'],
  ['data.win.system.systemTime', 'Windows 원본 시각(UTC)'],
  ['timestamp', 'Wazuh가 경보를 만든 시각'],
  ['rule.id · rule.level', 'Wazuh 규칙 번호 · 수준'],
  ['id', 'Wazuh 경보 식별값'],
  ['_index · _id', '인덱서의 인덱스와 문서 식별자']], [58, 69]),
 p('timestamp와 원본 시각은 다를 수 있다. 13장의 31115는 timestamp가 12-05인데 원문은 11-27이었다. 기록 번호는 채널 · 컴퓨터와 함께 적는다(1장 Q01-02, 3장 C03-08).'),
 h('office-win01의 채널과 이벤트'),
 p('열흘 동안 office-win01에서 Wazuh까지 온 기록을 채널과 이벤트 번호로 센다. 기간은 12장 · 13장과 같다.'),
 c(EVENTS, 'office-win01 기록을 채널 · 이벤트 번호로 센다.',
   'terms 안의 terms는 채널마다 이벤트 번호를 다시 나눈다. size는 채널 8개, 번호 12개까지이다.',
   '2,413건, 채널 6개가 나온다.'),
 screen('devtools-event-ids', '열흘간 office-win01의 채널과 이벤트 번호.'),
 table(['채널', '건수', '많은 이벤트 번호(건수)'], [
  ['Sysmon/Operational', '975', '1(457) · 11(358) · 13(154) · 10(4) · 255(2)'],
  ['Security', '255', '4688(191) · 4625(14) · 4624(8) · 4719(8) · 4634(7) · 4738(4) …'],
  ['PowerShell/Operational', '206', '4104(206)'],
  ['Windows Defender/Operational', '195', '2001(73) · 5007(72) · 1151(44) · 1116(1) · 1117(1) …'],
  ['Application', '167', '16384(150) · 1003(7) · 6000(4) …'],
  ['System', '42', '7040(35) · 10010(4) · 104(1) · 7045(1) …']], [42, 15, 70]),
 p('Wazuh에 온 기록은 경보가 된 것만이다. Sysmon 3 · 22는 이 기간에 없다. 6장에서 원본에는 Sysmon 3이 있었지만 경보가 되지 않았다. 원본에 있는지는 Windows에서 Get-WinEvent로, Manager가 받았는지는 archives에서 확인한다(부록 F).'),
 h('Windows 이벤트 찾아보기'),
 table(['채널 · 번호', 'Wazuh(수준)', '관찰 내용', '장'], [
  ['Security 4625', '60122(5) · 60204(10)', '로그온 실패 · Status · SubStatus', '2'],
  ['Security 4740', '60115(9)', '계정 잠금', '2'],
  ['Security 4624', '60106(3) · 92657(6) · 92653(3)', '로그온 성공 · 유형 · 주소', '2 · 3'],
  ['Security 4648', '—', '명시적 자격 증명 사용', '3'],
  ['Security 4720 · 4732 · 4738', '60109(8) · 60154(12) · 60110(8)', '계정 생성 · 그룹 추가 · 변경', '3'],
  ['Security 4719', '60112(8)', '감사 정책 변경', '3 · 8'],
  ['System 7045', '61138(5)', '서비스 등록', '4'],
  ['Security 4697', '—', '서비스 등록(수행 계정 포함)', '4'],
  ['Security 4698', '60228(4)', '예약 작업 생성', '4'],
  ['Sysmon 13', '92302(6) · 92307(3)', '레지스트리 값 설정', '4'],
  ['Sysmon 1', '92057(12) · 92073(6)', '프로세스 생성 · 부모 · 명령줄', '5'],
  ['PowerShell 4104', '91837(4) · 91809(10) · 91815(4)', '스크립트 블록 내용', '5 · 6'],
  ['Sysmon 10', '92900(12)', 'LSASS 접근(권한 값에 따라)', '6'],
  ['Sysmon 3 · 22', '—', '네트워크 연결 · DNS 질의', '6'],
  ['Security 1102 · System 104', '63103(5) · 63104(5)', '로그 삭제', '7'],
  ['Defender 1116 · 1117', '62123(12) · 62124(3)', '탐지 · 조치', '7'],
  ['Defender 5007', '62154(5)', '설정 변경', '1 · 7']], [40, 36, 41, 10]),
 p('"—"는 이 책의 실행에서 해당 원본에 경보가 나지 않았다는 뜻이다. 원본은 Manager의 archives에만 있다(3장 · 4장 · 6장). Sysmon 10의 4건은 svchost가 lsass를 연 시스템 동작이다(6장 실습의 0x1000은 92900이 아니다). 원본 검색은 data.win.system.eventID로 한다(2장 Q02-01). rule.id로 찾으면 경보가 된 기록만 나온다.'))

b.section('C  주소 필드',
 p('출발지 주소는 기록의 종류마다 다른 필드에 들어 있다. 한 필드만 검색하면 다른 종류의 기록이 빠진다. 열흘 동안 각 필드가 있는 문서를 센다.'),
 c(ADDR, '주소 필드마다 값이 있는 문서를 센다.',
   'filters는 이름을 붙인 조건마다 문서를 센다. exists는 필드에 값이 있는 문서이다.',
   '필드 7개의 건수가 나온다. ar은 0이다.'),
 screen('devtools-address-fields', '주소 필드별 문서 수.'),
 table(['필드', '문서', '기록의 종류(주요 규칙)'], [
  ['data.network.source.ip', '721,850', 'Core 네트워크 센서 기록(110005 · 110003 · 110007 …)'],
  ['data.transaction.remote_address', '154,819', 'ModSecurity 감사 기록(119670 · 119671 · 119672)'],
  ['agent.ip', '2,450', '에이전트 자신의 주소(office-win01 · office-pc01)'],
  ['data.srcip', '996', '웹 접근 · SSH · WAF 차단(31101 · 30411 · 5710 …)'],
  ['data.src_ip', '77', 'Suricata 경보(86601)'],
  ['data.win.eventdata.ipAddress', '17', 'Windows 로그온 4625 · 4624(60122 · 92657 …)'],
  ['data.parameters.alert.data.srcip', '0', '자동 대응 기록(651 · 652)']], [55, 17, 55]),
 p('agent.ip는 기록을 보낸 에이전트의 주소이다. 통신의 출발지가 아니다. 출발지를 찾을 때는 위의 다섯 필드를 함께 검색한다(11장 Q11-01, 12장 Q12-01).'),
 p('ar이 0인 이유는 10장에서 보았다. 자동 대응은 office-pc01에서 실행되었지만, office-pc01의 에이전트가 active-responses.log를 수집하지 않는다. 그래서 651 · 652 경보가 없다. 자동 대응의 근거는 office-pc01의 active-responses.log와 iptables에서 확인한다.'),
 box('blind', 'data.win.eventdata.ipAddress는 17건뿐이다. Windows 기록 대부분에는 주소가 없다. 주소로 찾지 못한 Windows 기록은 계정 · 시각 · 로그온 ID로 피벗한다(12장 12.3).'))

b.section('D  DQL과 Dev Tools',
 h('DQL 기본형'),
 table(['표현', '뜻'], [
  ['필드:값', '필드가 값과 같은 문서'],
  ['필드:"공백 있는 값"', '여러 단어를 한 값으로 찾는다'],
  ['필드:(A or B)', '필드가 A 또는 B인 문서'],
  ['A and B · A or B · not A', '조건 결합 · 제외'],
  ['(A or B) and C', '괄호로 결합 범위를 정한다'],
  ['필드:*', '필드에 값이 있는 문서'],
  ['rule.level:(10 or 11 or 12)', '수준을 값으로 나열한다(11장 Q11-04)']], [55, 72]),
 p('Core의 웹 방화벽은 Discover의 범위 검색(rule.level >= 10 같은 비교식)을 막는다(11장). 수준은 값을 나열하고, 범위가 필요하면 Dev Tools의 JSON 본문을 쓴다. JSON 본문의 range는 막지 않는다.'),
 h('Dev Tools 요청의 부품'),
 table(['부품', '하는 일', '장'], [
  ['_count', '조건에 맞는 문서 수', '12'],
  ['_field_caps', '필드의 자료형', '12'],
  ['bool · filter · range', '기간 · 수준 조건', '12 · 13'],
  ['multi_match', '여러 주소 필드를 한 번에 검색', '13'],
  ['terms · sum_other_doc_count', '값별 건수 · 목록 밖의 건수', '12 · 13'],
  ['filters · exists', '이름 붙인 조건별 건수', '부록'],
  ['date_histogram · time_zone', '시간 묶음', '12 · 13'],
  ['sum · script', '수준 제곱 합 같은 계산 지표', '13'],
  ['bucket_sort', '묶음을 지표로 정렬해 상위만 남긴다', '13']], [42, 70, 15]),
 p('terms는 상위 값만 돌려준다. sum_other_doc_count가 0이 아니면 목록 밖에 값이 더 있다(12장). date_histogram에는 time_zone을 넣는다. 넣지 않으면 시간 묶음이 UTC 기준이 된다.'),
 h('결과가 다를 때'),
 table(['현상', '확인'], [
  ['Discover 결과가 0건', '기간 · 데이터 보기(wazuh-alerts-*) · 따옴표 · 필드 이름'],
  ['요청이 403으로 막힘', 'Discover의 범위 검색인지 본다. Dev Tools JSON으로 바꾼다'],
  ['Discover와 _count 건수가 다름', '기간 끝의 포함 여부(lt · lte) · 시간대'],
  ['terms 합이 전체보다 작음', 'sum_other_doc_count · size'],
  ['시간 묶음이 9시간 밀림', 'date_histogram의 time_zone']], [45, 82]))

b.section('E  로그 · 설정 위치',
 table(['실행 위치', '경로와 용도'], [
  ['siem 컨테이너', '/var/ossec/etc/ossec.conf\nManager 설정(자동 대응 · 수집 · 통합)'],
  ['siem 컨테이너', '/var/ossec/logs/archives/\n받은 기록 전체(logall_json)'],
  ['siem 컨테이너', '/var/ossec/ruleset/rules/ · /var/ossec/etc/xoc-rules/\n기본 규칙 · Core 규칙'],
  ['siem 컨테이너', '/var/ossec/bin/agent_control -l\n에이전트 목록과 상태'],
  ['siem 컨테이너', '/var/ossec/integrations/virustotal.py\nVirusTotal 통합(9장)'],
  ['ips 컨테이너', '/var/log/suricata/eve.json\nSuricata 경보 원본(11장)'],
  ['office-pc01 컨테이너', '/var/ossec/logs/active-responses.log\n자동 대응 실행 기록(10장)'],
  ['Windows 실습 PC', 'C:\\Program Files (x86)\\ossec-agent\\ossec.conf\n에이전트 설정 · localfile(1장)'],
  ['Windows 실습 PC', 'C:\\Program Files (x86)\\ossec-agent\\ossec.log\n에이전트 연결 · 오류(1장)'],
  ['Core VM', '/var/lib/xocrange/backups/\n설치 전 복구 지점']], [38, 89]),
 p('Core의 설정은 xoc update로만 바꾼다. siem 컨테이너 안의 파일을 직접 고치면 다음 업데이트에서 되돌아간다. 이 책의 실습은 컨테이너 안에서 읽기만 했다.'))

b.section('F  수집 장애 점검표',
 fig('check-path', '도식 A-1. 기록이 사라진 곳을 앞에서부터 찾는다.'),
 table(['확인 지점', '질문', '이 책의 예'], [
  ['원본', '그 컴퓨터 · 채널 · 파일에 기록이 있는가', '6장 Sysmon 22 없음(DNS 캐시)'],
  ['생성 정책', '감사 정책 · Sysmon 설정 · Script Block이 켜져 있는가', '4장 4697은 감사를 켠 뒤에 남음'],
  ['에이전트', '실행 중인가 · 연결됐는가 · localfile에 있는가', '10장 506 · 504 사이 4046 없음'],
  ['Manager', '디코더 · 규칙이 경보를 만드는가 · archives에 있는가', '3장 4648 · 6장 Sysmon 3은 archives에만'],
  ['인덱서', '적재됐는가 · 보존 기간 안인가', '12장 11-30 ~ 12-04 수집 없음'],
  ['화면', '기간 · 시간대 · 데이터 보기 · 필터가 맞는가', '13장 31115의 두 시각']], [22, 55, 50]),
 p('각 지점에서 확인한 시각과 근거를 적는다. 에이전트가 Active여도 특정 채널이 수집된다는 뜻은 아니다. 기록이 처음 사라진 지점을 찾으면 그 뒤는 볼 필요가 없다.'),
 h('수집 상태 경보'),
 table(['rule.id(수준)', '뜻', '장'], [
  ['506(3)', '에이전트 정상 중지', '10'],
  ['504(3)', '에이전트 연결 끊김', '10'],
  ['503(3)', '에이전트 시작', '10'],
  ['19005(9)', 'SCA 점수 요약(검사마다 한 건)', '8']], [30, 82, 15]),
 p('506 · 504와 다음 503 사이가 수집 공백이다. 그 사이의 Windows 기록은 Wazuh에 없다(10장).'))

b.section('G  조사 기록 양식',
 p('사건마다 아래 항목을 적는다. examples/rev02/appendix/investigation-template.md에 같은 양식이 있다. 다른 사람이 같은 조건으로 검색해 같은 원문을 찾을 수 있을 만큼 구체적으로 적는다.'),
 table(['항목', '적을 값'], [
  ['범위', '시작 · 끝 · 시간대, 데이터 보기, 대상 호스트 · 계정'],
  ['입력 · 결과', '실행 위치, 입력 번호와 원문, 건수 · 응답'],
  ['원본 식별', '컴퓨터 · 채널 · eventID · eventRecordID 또는 파일 · 원문 시각'],
  ['경보 식별', 'agent.name · rule.id · id · _index · _id · timestamp'],
  ['연결 근거', '직접 · 연결 · 후보 · 미귀속과 그 근거(주소 · 세션 · 계정 · 이름)'],
  ['확인한 사실', '기록으로 확인한 동작과 영향'],
  ['미확인', '가설 · 필요한 자료 · 수집 공백'],
  ['조치', '담당자 · 승인 범위 · 영향'],
  ['종결', '재조회 결과 · 원상복구 확인']], [30, 97]),
 p('연결 근거의 네 등급은 13장 13.1과 같다. 시간상 가까운 기록은 후보까지만 적는다. 미귀속 기록도 지우지 않고 근거와 함께 남긴다.'))

b.section('H  원상복구 점검표',
 p('실습 전에 있던 것과 이번에 만든 것을 나누어 적는다. 원상복구는 이번에 만든 대상에만 한다. 이벤트 로그는 조사 근거이므로 지우지 않는다(7장은 삭제 자체가 실습이다).'),
 table(['장', '만든 것 · 바꾼 것', '되돌림'], [
  ['2', '터널 · 목록 파일 · FreeRDP 인증서 · 잠금 정책', 'C02-16~20(victim은 3장에서 지움)'],
  ['3', 'victim · book2_ch03 계정 · 감사 정책', 'C03-13 · C03-16~18'],
  ['4', '서비스 · 예약 작업 · Run 값 · 감사 정책', 'C04-20~25'],
  ['5', 'C:\\Windows\\Temp\\book2_ch05의 파일 4개', 'C05-21~23'],
  ['6', '없음(기준값 확인)', 'C06-16'],
  ['7', '실습 폴더(지운 로그는 되돌리지 않음)', 'C07-17'],
  ['8', '프로세스 생성 감사 · 명령줄 값', 'C08-12'],
  ['9', '시험 파일 2개', 'C09-11'],
  ['10', '공격 단말의 파일 · 에이전트 재시작', 'C10-19 · C10-20'],
  ['11 ~ 13', '없음(읽기만)', '—']], [12, 70, 45]),
 p('각 장의 끝에서 공통으로 확인하는 값은 WazuhSvc · Sysmon64 Running, Defender 실시간 보호 · 변조 방지 True, 감사 정책이 그 장의 기준값과 같은지이다.'))

b.section('I  예제 파일과 참고 자료',
 p('examples/rev02/chapter01~13에 각 장의 복사용 입력이 있다. 파일 이름은 본문의 번호와 같다(C02-05.txt). examples/rev02/appendix에는 DA-01 · DA-02와 조사 기록 양식이 있다. 12장 · 13장의 응답 원문은 같은 폴더의 devtools-*.txt이다.'),
 p('예시의 주소 · 기록 번호 · 시각은 자기 기록에서 읽은 값으로 바꾼다. 결과가 다르면 다음 입력으로 넘어가기 전에 그 절의 "결과가 다를 때"를 본다. 각 장의 측정 기록과 검토 기록은 저장소의 editorial/rev02/chapterNN-measure.md · chapterNN-review.md이다.'),
 h('참고 자료'),
 link('2권 집필 저장소', 'https://github.com/mrgrit/hack_ir_with_wazuh_book_2'),
 link('xOC Range Core 릴리스 · ' + RELEASE, 'https://github.com/mrgrit/hack_ir_release/releases'),
 link('Wazuh 문서 · Rules classification', 'https://documentation.wazuh.com/current/user-manual/ruleset/rules/rules-classification.html'),
 link('Microsoft Learn · Sysmon', 'https://learn.microsoft.com/sysinternals/downloads/sysmon'),
 link('OpenSearch 문서 · DQL', 'https://docs.opensearch.org/latest/dashboards/dql/'),
 link('OpenSearch 문서 · Filters', 'https://docs.opensearch.org/latest/aggregations/bucket/filters/'),
 link('OpenSearch 문서 · Exists', 'https://docs.opensearch.org/latest/query-dsl/term/exists/'),
 brk=True)

if __name__ == '__main__':
    b.save()
