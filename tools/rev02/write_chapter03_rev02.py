"""REV02 chapter 3 (book 2): credentials and account privilege changes. Every output quoted here was measured on
the xoc-core VM (192.168.0.37, release xocrange-core-20261206-3f0692a, 2026-12-06). Measurements and
incidents are in editorial/rev02/chapter03-measure.md, the plan in chapter03-plan.md."""
from rev02_common import *
b=Chapter(3,'자격 증명과 계정 권한의 변화');c=b.command
fig=lambda name,cap:image(f'assets/figures/rev02/chapter03/{name}.png',cap)
from chapter03_screens import screen, ref
RELEASE='xocrange-core-20261206-3f0692a'
WPS='Windows 실습 PC · 관리자 PowerShell';DISC='독자 PC · Discover';SIEM='siem 컨테이너 · 셸'

b.section('3장  자격 증명과 계정 권한의 변화',
 p('2장에서는 밖에서 들어오는 로그온을 보았다. 이 장에서는 이미 로그온한 사용자가 다른 자격 증명을 쓰거나, 계정과 그룹, 감사 정책을 바꿀 때 Windows가 남기는 기록을 본다. 침입자가 첫 접속 뒤에 권한을 넓히고 흔적을 줄이려 할 때 남는 기록이다.'),
 p('모든 실습은 Windows 실습 PC의 관리자 PowerShell에서 한다. 같은 동작이 Security 이벤트로는 어떻게 남고, Wazuh 경보로는 어떻게 남는지 나란히 비교한다.'),
 h('학습 목표'),ul('명시적 자격 증명 사용(4648)과 그 결과인 네트워크 로그온(4624 유형 3)을 이어 읽는다.','경보가 없는 기록을 Manager의 archives에서 찾아 "경보 없음"과 "수집 안 됨"을 구분한다.','4624 유형 9(NewCredentials)에서 로컬 계정과 네트워크용 계정을 구분한다.','계정 생성·그룹 변경·감사 정책 변경 기록(4720·4732·4719)을 SID로 잇고, 경보 수준과 실제 위험을 나눠 판단한다.'),
 fig('roadmap','도식 3-1. 3장 학습 순서.'),
 h('준비와 완료 기준'),
 table(['항목','내용'],[
 ['실행 위치','Windows 실습 PC의 관리자 PowerShell과 이벤트 뷰어, siem 컨테이너 셸, 독자 PC의 Discover'],
 ['선행 조건','2장을 마쳤다. victim 계정이 있고 그 암호를 안다. Core가 '+RELEASE+' 이상이다.'],
 ['소요 시간','약 50분'],
 ['완료 기준','3.8의 원상복구 점검표를 모두 확인한다.'],
 ['결과가 다를 때','각 절의 "결과가 다를 때"와 부록 B를 따른다.']],[29,98]),
 box('field','이 장의 계정 생성과 감사 정책 변경은 실습 PC에서만 한다. 운영 PC에서 감사 정책을 끄면 그동안의 기록이 남지 않는다.'),
 brk=True,level='chapter')

b.section('3.1  실습 전 기준값',
 p('계정과 그룹, 감사 정책은 이 장에서 바꿀 대상이다. 바꾸기 전에 현재 값을 적어 두면 3.8에서 원상복구를 확인할 수 있다. 1장 1.6과 같이 Windows 화면에서 관리자 PowerShell을 연다.'),
 c('Get-LocalUser | Format-Table Name,Enabled,SID\nGet-LocalGroupMember -SID S-1-5-32-544\nGet-LocalGroupMember -SID S-1-5-32-555','로컬 계정과 Administrators, Remote Desktop Users 구성원을 기록한다.','Get-LocalUser는 로컬 계정 목록을 출력한다. S-1-5-32-544는 Administrators, S-1-5-32-555는 Remote Desktop Users의 SID이다. 그룹 이름은 표시 언어에 따라 다르므로 SID로 지정한다.','Docker와 victim이 Enabled True이다. Administrators에는 Administrator와 Docker, Remote Desktop Users에는 victim이 있다.',where=WPS),
 c('auditpol.exe /get /subcategory:"Logon","Logoff","Special Logon",\n  "User Account Management","Security Group Management",\n  "Audit Policy Change"','이 장에서 쓰는 감사 하위 범주의 설정을 기록한다.','auditpol.exe /get /subcategory는 지정한 감사 하위 범주의 설정을 출력한다. 쉼표로 여러 개를 한 번에 지정한다. 한 줄로 입력한다.','아래와 같다. 다른 값이면 사건 노트에 적고 진행한다.',where=WPS),
 code('Category/Subcategory                      Setting\nLogon/Logoff\n  Logoff                                  Success\n  Special Logon                           Success\n  Logon                                   Success and Failure\nPolicy Change\n  Audit Policy Change                     Success\nAccount Management\n  Security Group Management               Success\n  User Account Management                 Success'),
 table(['감사 하위 범주','이 장에서 남기는 이벤트'],[
 ['Logon','4624 로그온 성공, 4648 명시적 자격 증명 사용'],
 ['Special Logon','4672 특수 권한 할당'],
 ['User Account Management','4720 생성, 4738 변경, 4726 삭제'],
 ['Security Group Management','4732·4733 로컬 그룹 추가·제거, 4728·4729 전역 그룹 추가·제거'],
 ['Audit Policy Change','4719 감사 정책 변경']],[50,77]),
 c('Get-Service Seclogon,LanmanServer,LanmanWorkstation |\n  Format-Table Name,Status,StartType\nnet.exe share','파일 공유 서비스와 공유 목록을 기록한다.','LanmanServer는 SMB 서버, LanmanWorkstation은 SMB 클라이언트 서비스이다. Seclogon은 runas가 쓰는 보조 로그온 서비스이다. net.exe share는 이 PC가 공유하는 폴더를 출력한다.','LanmanServer·LanmanWorkstation이 Running, Seclogon은 Stopped(Manual)이다. 공유는 ADMIN$·C$·IPC$이다.',where=WPS),
 p('C$와 ADMIN$는 관리 공유이다. Administrators 구성원만 접근할 수 있다. 3.2에서 이 점을 이용한다.'))

b.section('3.2  명시적 자격 증명과 네트워크 로그온',
 p('로그온한 사용자가 다른 계정의 이름과 암호를 직접 넣어 접속하는 것을 명시적 자격 증명 사용이라고 한다. runas, 네트워크 드라이브 연결, 원격 관리 도구가 이렇게 동작한다. 훔친 암호로 다른 PC에 접속할 때도 같은 기록이 남는다.'),
 p('Docker 세션에서 victim의 자격 증명으로 이 PC의 C$에 접속한다. 같은 PC라도 \\\\127.0.0.1\\C$로 접속하면 SMB 연결을 거치므로 네트워크 로그온이 된다.'),
 fig('explicit','도식 3-2. 명시적 자격 증명 사용과 남는 기록.'),
 box('predict','victim은 Administrators 구성원이 아니다. C$ 접속은 성공할까? 실패한다면 4625(로그온 실패)가 남을까, 4624(로그온 성공)가 남을까?'),
 c("$cred = Get-Credential -UserName victim `\n  -Message 'victim password (book 2 chapter 3)'",'victim의 자격 증명을 대화 상자로 받아 변수에 넣는다.','Get-Credential은 사용자 이름과 암호를 받는 대화 상자를 띄우고 PSCredential 객체를 돌려준다. 암호는 보안 문자열로 저장되어 화면과 명령 기록에 남지 않는다. 줄 끝의 백틱(`)은 다음 줄까지 한 명령이라는 뜻이다.','대화 상자의 암호 칸에 2장에서 정한 victim 암호를 입력하고 OK를 누른다. 프롬프트가 출력 없이 돌아온다.',where=WPS),
 p('REV01에서는 net.exe use에 암호를 그대로 썼다. 명령 줄은 Sysmon 이벤트 1의 CommandLine과 Wazuh 경보의 full_log에 남는다. 이 책은 암호를 명령 줄에 쓰지 않는다.'),
 c("New-PSDrive -Name B3 -PSProvider FileSystem `\n  -Root '\\\\127.0.0.1\\C$' -Credential $cred",'victim의 자격 증명으로 C$를 드라이브 B3에 연결한다.','New-PSDrive는 PowerShell 드라이브를 만든다. -Root는 연결할 경로, -Credential은 쓸 자격 증명이다. 작은따옴표는 $를 변수로 해석하지 않게 묶는다.','빨간 오류 New-PSDrive : Access is denied가 나온다. 드라이브는 만들어지지 않는다.',where=WPS),
 c('Get-PSDrive B3 -ErrorAction SilentlyContinue\nnet.exe use','드라이브와 SMB 연결이 남지 않았는지 확인한다.','-ErrorAction SilentlyContinue는 대상이 없을 때 오류를 표시하지 않는다. net.exe use는 현재 SMB 연결 목록을 출력한다.','Get-PSDrive는 출력이 없다. net.exe use에는 1장의 Z:(\\\\host.lan\\Data)만 있다.',where=WPS),
 h('이벤트 뷰어에서 4648 찾기'),
 p('이벤트 뷰어에서 Windows Logs → Security를 선택하고 Filter Current Log...의 Event IDs 칸에 4648,4624,4634를 입력한다. C03-05를 실행한 시각의 4648을 선택한다.'),
 screen('ev-4648','4648 · 명시적 자격 증명 사용.'),
 p('화면 왼쪽 Custom Views의 항목은 저자가 촬영을 위해 기록 한 건만 고른 보기이다. 독자는 필터 결과에서 같은 기록을 고른다. 설명 칸을 아래로 내리면 Target Server와 Network Information이 있다.'),
 table(['항목','값','읽는 법'],[
 ['Subject','OFFICE-WIN01\\Docker · Logon ID 0x3A5CF','자격 증명을 넣은 쪽. 지금 로그온한 세션'],
 ['Account Whose Credentials Were Used','victim','넣은 자격 증명의 계정'],
 ['Target Server Name','OFFICE-WIN01','접속하려 한 서버'],
 ['Process ID / Name','0x4 / -','SMB 클라이언트(System 프로세스)가 대신 로그온했다'],
 ['Network Address · Port','127.0.0.1 · 445','SMB 포트']],[42,40,45]),
 p('같은 시각의 4624를 선택한다. 4648 바로 다음 기록이다.'),
 screen('ev-4624-victim','4624 · victim의 네트워크 로그온.'),
 table(['항목','값','읽는 법'],[
 ['Logon Type','3','네트워크 로그온'],
 ['Subject Security ID','NULL SID','네트워크 로그온은 요청한 로컬 세션이 없다'],
 ['New Logon','victim · Logon ID 0x142129C','새로 만들어진 victim 세션'],
 ['Elevated Token','No','관리자 권한이 없는 토큰'],
 ['Source Network Address','127.0.0.1','이 PC 자신'],
 ['Logon Process / Package','NtLmSsp / NTLM V2','NTLM 인증']],[42,40,45]),
 p('예상과 비교한다. 4625는 없다. victim의 암호는 맞았고 로그온은 성공했다. 거부는 그다음 단계, C$의 공유 권한에서 났다. 인증 성공과 접근 허용은 다른 단계이다. 4624만 보고 "C$에 접근했다"고 쓰지 않는다.'),
 h('PowerShell로 같은 기록 읽기'),
 c("$f = @{ LogName='Security'; Id=4648,4624,4634;\n  StartTime=(Get-Date).AddMinutes(-10) }\nGet-WinEvent -FilterHashtable $f | Sort-Object RecordId |\n  Format-Table TimeCreated,Id,RecordId -AutoSize",'최근 10분의 4648·4624·4634를 기록 번호 순서로 본다.','-FilterHashtable은 로그 이름·이벤트 ID·시작 시각으로 기록을 고른다. Sort-Object RecordId는 기록 번호가 작은 것부터 정렬한다.','같은 초에 4648 → 4624 → 4634가 이어진다. 다른 4624가 섞여 있으면 C03-05의 시각으로 고른다.',where=WPS),
 code('TimeCreated            Id RecordId\n-----------            -- --------\n12/6/2026 9:05:34 PM 4648     2529\n12/6/2026 9:05:34 PM 4624     2530\n12/6/2026 9:05:34 PM 4634     2531'),
 p('4634는 같은 Logon ID 0x142129C의 로그오프이다. 접근이 거부되자 세션이 바로 닫혔다.'),
 h('Discover에서 확인'),
 c('agent.name:"office-win01" and data.win.system.eventID:"4624"\n  and data.win.eventdata.targetUserName:"victim"','victim의 4624 경보를 찾는다.','2장 Q02-04와 같은 형식이다. targetUserName은 New Logon의 계정 이름이다.','맨 위가 이번 기록으로 규칙 60106(Windows Logon Success, 수준 3)이다. 아래 두 건은 2장의 RDP 로그온(92653·92657)이다.',where=DISC,prefix='Q'),
 screen('discover-4624-victim','victim의 4624 경보.'),
 screen('discover-4624-victim-fields','이번 4624의 data.win.eventdata 필드.',110),
 p('2장의 유형 3 로그온은 92657(수준 6, 원격 로그온)이었다. 이번에는 출발지가 127.0.0.1이라 일반 로그온 성공 규칙 60106이 붙었다. 같은 이벤트 ID와 유형이어도 필드 값에 따라 규칙이 다르다.'),
 h('결과가 다를 때'),
 p('C03-05가 성공하고 B3 드라이브가 생기면 victim이 Administrators 구성원인지 C03-01로 확인한다. 4625 SubStatus 0xc000006a가 남으면 C03-04에서 입력한 암호가 다르다. C03-04부터 다시 실행한다.'))

b.section('3.3  경보와 보관 기록',
 p('3.2의 4648을 Discover에서 찾는다.'),
 c('agent.name:"office-win01" and data.win.system.eventID:"4648"','4648 경보를 찾는다.','이벤트 ID 하나로 고른다.','No Results가 나온다.',where=DISC,prefix='Q'),
 screen('discover-4648','4648 검색 결과 없음.'),
 p('결과가 없다고 해서 Wazuh가 기록을 받지 못한 것은 아니다. 1장 1.9에서 본 것처럼 Manager는 받은 기록 전체를 archives에, 규칙과 일치한 기록만 alerts에 쓴다. Discover의 wazuh-alerts-*에는 경보만 있다. 4648과 일치하는 기본 규칙이 없으므로 경보가 되지 않았다.'),
 p('C01-02로 siem 컨테이너의 셸에 들어간 뒤 archives에서 기록 번호로 찾는다. 기록 번호는 C03-07에서 본 4648의 값으로 바꾼다.'),
 c("grep -rh '\"eventRecordID\":\"2529\"' /var/ossec/logs/archives/ \\\n  | grep office-win01 | head -n 1 | python3 -m json.tool\nexit",'Manager가 받은 4648 기록을 archives에서 찾는다.','1장 C01-22와 같은 형식이다. 2529를 독자의 기록 번호로 바꾼다.','data.win.system.eventID가 4648, eventdata의 targetUserName이 victim, ipAddress가 127.0.0.1, ipPort가 445이다. 출력에 rule 항목이 없다. 규칙과 일치하지 않았다는 뜻이다.',where=SIEM),
 code('    "timestamp": "2026-12-06T12:05:36.097+0000",\n    "agent": {\n        "id": "002",\n        "name": "office-win01",\n...\n            "eventdata": {\n                "subjectUserName": "Docker",\n                "subjectLogonId": "0x3a5cf",\n                "targetUserName": "victim",\n                "targetServerName": "OFFICE-WIN01",\n                "processId": "0x4",\n                "ipAddress": "127.0.0.1",\n                "ipPort": "445"\n            }'),
 table(['기록','alerts(경보)','archives(보관)'],[
 ['4648 · 2529','없음','있음 · rule 없음'],
 ['4624 · 2530','60106 · 수준 3','있음'],
 ['4634 · 2531','60137 · 수준 3','있음']],[40,44,43]),
 box('blind','Core의 archives는 Indexer에 색인하지 않는다. Manager의 파일에만 있고 약 10분마다 날짜별 파일로 넘어간다. 경보가 없는 기록은 Discover로 찾을 수 없다. 이 PC에서 4648이 자주 필요하면 사용자 규칙을 만들어 경보로 올린다. 규칙 작성은 4권에서 다룬다.'),
 p('조사 메모에는 세 가지를 구분해 쓴다. "경보 없음"은 alerts에 없다는 뜻이다. "수집 안 됨"은 archives에도 없다는 뜻이다. "기록 안 됨"은 Windows의 Security에도 없다는 뜻이다. 각각 원인과 다음 확인 위치가 다르다.'),
 table(['상태','확인한 곳','다음 확인'],[
 ['경보 없음','Discover에 없음, archives에 있음','규칙 · 수준'],
 ['수집 안 됨','archives에 없음, Windows에 있음','에이전트 채널 설정 · 연결(1장 도식 1-6)'],
 ['기록 안 됨','Windows Security에 없음','감사 정책(3.1, 3.7)']],[28,52,47]))

b.section('3.4  다른 이름으로 나가는 로그온',
 p('runas /netonly는 로컬에서는 지금 계정 그대로 두고, 네트워크로 나갈 때만 다른 자격 증명을 쓰는 프로그램을 실행한다. 이때 Windows는 로그온 유형 9(NewCredentials)를 남긴다. 공격 도구도 훔친 자격 증명을 쓸 때 같은 방식을 쓴다.'),
 p('runas는 암호를 입력받는다. 이 책은 같은 Windows 함수 LogonUserW를 PowerShell에서 직접 불러 유형 9를 만든다. 유형 9는 로그온할 때 암호를 확인하지 않는다. 암호는 네트워크로 나갈 때 비로소 쓰인다. 그래서 없는 계정과 빈 암호로도 성공한다.'),
 c("Add-Type -TypeDefinition @'\nusing System;\nusing System.Runtime.InteropServices;\npublic static class BookLogon {\n [DllImport(\"advapi32.dll\", CharSet=CharSet.Unicode, SetLastError=true)]\n public static extern bool LogonUserW(string user, string domain,\n   string password, int type, int provider, out IntPtr token);\n [DllImport(\"kernel32.dll\", SetLastError=true)]\n public static extern bool CloseHandle(IntPtr handle);\n}\n'@",'LogonUserW와 CloseHandle을 PowerShell에서 부를 수 있게 정의한다.','Add-Type은 C# 코드를 컴파일해 현재 세션에 형식을 추가한다. DllImport는 Windows DLL의 함수를 불러오는 선언이다. @\' … \'@는 여러 줄 문자열이며 닫는 \'@는 줄의 맨 앞에 쓴다.','출력 없이 프롬프트가 돌아온다. 컴파일 중에 임시 파일이 생긴다. 3.5에서 다시 본다.',where=WPS),
 c("$handle = [IntPtr]::Zero\n[BookLogon]::LogonUserW('fakeadmin','CORP','',9,3,[ref]$handle)\n[BookLogon]::CloseHandle($handle)",'fakeadmin@CORP라는 네트워크용 이름으로 유형 9 로그온을 만들고 바로 닫는다.','인자는 차례로 계정 이름, 도메인, 암호, 로그온 유형, 공급자이다. 9는 LOGON32_LOGON_NEW_CREDENTIALS, 3은 LOGON32_PROVIDER_WINNT50이다. [ref]$handle에 새 로그온 세션의 토큰이 들어온다. CloseHandle은 토큰을 닫는다.','True가 두 번 출력된다. 첫 번째는 로그온, 두 번째는 토큰 닫기의 결과이다. 실습 PC에는 fakeadmin 계정도 CORP 도메인도 없다.',where=WPS),
 h('이벤트 뷰어에서 유형 9 찾기'),
 p('Security 필터의 Event IDs를 4624,4672로 바꾸고 C03-10을 실행한 시각의 4624를 선택한다.'),
 screen('ev-4624-type9','4624 · 로그온 유형 9.'),
 table(['항목','값','읽는 법'],[
 ['Subject','Docker · Logon ID 0x3A5CF','로그온을 요청한 세션'],
 ['Logon Type','9','NewCredentials'],
 ['Elevated Token','Yes','관리자 토큰을 그대로 복제했다'],
 ['New Logon','Docker · Logon ID 0x13A4218','로컬에서는 여전히 Docker'],
 ['Network Account Name / Domain','fakeadmin / CORP','네트워크로 나갈 때 쓸 이름. 확인되지 않은 값'],
 ['Logon Process / Package','Advapi / Negotiate','LogonUser 함수로 만든 로그온'],
 ['Process Name','…\\powershell.exe','함수를 부른 프로그램']],[42,40,45]),
 p('같은 초에 4672(Special privileges assigned to new logon)가 같은 Logon ID로 남는다. Docker가 관리자이므로 새 세션에도 SeDebugPrivilege 같은 특수 권한이 붙었다.'),
 p('유형 9의 New Logon은 로컬 계정 이름이다. 실제로 밖에 내보낼 이름은 Network Account Name에만 있다. 이 값은 Windows가 확인하지 않은 문자열이다. 이 세션으로 다른 PC에 접속하면 그때 4648이 남고, 상대 PC에 fakeadmin의 로그온 시도가 남는다.'),
 h('Discover에서 확인'),
 c('agent.name:"office-win01" and data.win.system.eventID:"4624"\n  and data.win.eventdata.logonType:"9"','유형 9 로그온 경보를 찾는다.','2장 Q02-04와 같은 형식이다.','규칙 67022(Non network or service local logon, 수준 3) 한 건이 나온다.',where=DISC,prefix='Q'),
 screen('discover-type9','유형 9 로그온 경보.'),
 screen('discover-type9-fields','유형 9 경보의 data.win.eventdata 필드.',110),
 p('Wazuh 필드 이름은 targetOutboundUserName(fakeadmin), targetOutboundDomainName(CORP)이다. 규칙 설명은 "로컬 로그온"이고 수준은 3이다. 경보 목록만 보면 다른 이름으로 나가려 한 사실이 드러나지 않는다. 유형 9 경보는 targetOutboundUserName을 함께 본다.'),
 table(['이벤트','규칙','수준'],[
 ['4624 유형 9','67022','3'],
 ['4672','67028','3'],
 ['4634(세션 종료)','67023','3']],[50,40,37]))

b.section('3.5  경보 수준과 실제 위험',
 p('3.4의 실습 직후 Discover에 수준 15 경보가 나타났다. 이 장에서 가장 높은 수준이다.'),
 c('agent.name:"office-win01" and rule.id:"92213"','수준 15 경보 92213을 모두 찾는다.','규칙 ID 하나로 고른다.','최근 24시간의 92213이 여러 건 나온다. 설명은 모두 Executable file dropped in folder commonly used by malware이다.',where=DISC,prefix='Q'),
 screen('discover-92213','92213 경보 목록.'),
 screen('discover-92213-fields','C03-09 직후의 92213 · csc.exe가 만든 DLL.',110),
 p('92213은 Sysmon 이벤트 11(파일 생성)에서 실행 파일이 임시 폴더 같은 곳에 생기면 붙는다. 책의 실행에서 그날 office-win01에 난 92213은 일곱 건이다.'),
 table(['시각(KST)','Image','TargetFilename','원인'],[
 ['15:57:24 · 19:39:22 · 21:33:46','powershell.exe','__PSScriptPolicyTest_….ps1','PowerShell 시작 때의 실행 정책 확인'],
 ['20:28:28 (2건)','powershell.exe','4repuolm.dll · .cmdline','C03-09 Add-Type 컴파일 준비'],
 ['20:28:29','csc.exe','4repuolm.dll','C03-09 C# 컴파일러가 만든 DLL'],
 ['20:58:55','msedge.exe','cookies.json','Edge 첫 실행']],[30,24,37,36]),
 p('모두 공격이 아니다. PowerShell은 시작할 때마다 실행 정책을 확인하려고 임시 폴더에 작은 스크립트를 만들었다 지운다. Add-Type은 C# 컴파일러(csc.exe)로 임시 폴더에 DLL을 만든다. 규칙은 "어디에 무엇이 생겼는가"만 보므로 이런 동작에도 수준 15를 붙인다.'),
 p('반대로 공격자가 내려받은 실행 파일도 같은 경로에 생긴다. 수준만 보고 무시하거나 격리하지 않는다. 판단은 필드로 한다.'),
 table(['확인할 것','이번 기록','의심할 때'],[
 ['Image(만든 프로그램)','powershell.exe · csc.exe','브라우저 · 문서 프로그램이 실행 파일을 만듦'],
 ['TargetFilename','임시 폴더의 무작위 이름 DLL · __PSScriptPolicyTest','실행 파일 확장자 · 시작 프로그램 위치'],
 ['같은 시각의 다른 기록','C03-09 실행 시각과 같음','Sysmon 1(실행) · 3(네트워크)이 이어짐'],
 ['그 파일이 실행되었나','PowerShell 세션 안에서 불러옴','새 프로세스로 실행됨']],[34,45,48]),
 box('blind','경보 수준은 규칙 작성자가 정한 기본값이다. 같은 규칙이 정상 동작에도 반복해 붙으면 분석가가 그 경보를 보지 않게 된다. 반복되는 정상 패턴은 기록해 두고, 4권의 규칙 조정에서 예외를 만든다.'))

b.section('3.6  계정 생성과 관리자 그룹',
 p('침입자는 다시 들어올 수 있도록 계정을 만들고 Administrators에 넣는다. 흔적을 줄이려고 일을 마치면 그룹에서 빼고 계정을 지우기도 한다. 이 과정을 짧게 재현한다. 계정은 로그온하지 않으므로 암호 없이, 사용 안 함 상태로 만든다.'),
 c("$created = New-LocalUser -Name 'book2_ch03' -NoPassword `\n  -Disabled -Description 'Book chapter03 temporary lab'\n$created | Format-List Name,Enabled,SID",'암호 없는 사용 안 함 계정 book2_ch03을 만들고 SID를 확인한다.','-NoPassword는 암호 없이, -Disabled는 사용 안 함 상태로 만든다. 만든 계정 객체를 $created에 넣어 이후 명령에서 SID로 가리킨다.','Enabled False와 SID가 출력된다. SID의 마지막 숫자(RID)는 PC마다 다르다.',where=WPS),
 code('Name    : book2_ch03\nEnabled : False\nSID     : S-1-5-21-2997959811-1387219753-2904707526-1002'),
 c("Add-LocalGroupMember -SID 'S-1-5-32-544' -Member $created\nGet-LocalGroupMember -SID 'S-1-5-32-544' | Format-Table Name,SID",'book2_ch03을 Administrators에 넣고 구성원을 확인한다.','Add-LocalGroupMember는 로컬 그룹에 구성원을 추가한다. -Member에 계정 객체를 주면 SID로 추가한다.','구성원이 Administrator, book2_ch03, Docker 세 개이다.',where=WPS),
 code('Name                       SID\n----                       ---\nOFFICE-WIN01\\Administrator S-1-5-21-2997959811-1387219753-2904707526-500\nOFFICE-WIN01\\book2_ch03    S-1-5-21-2997959811-1387219753-2904707526-1002\nOFFICE-WIN01\\Docker        S-1-5-21-2997959811-1387219753-2904707526-1000'),
 c("Remove-LocalGroupMember -SID 'S-1-5-32-544' -Member $created\nRemove-LocalUser -SID $created.SID\nGet-LocalUser | Where-Object Name -EQ 'book2_ch03'",'그룹에서 빼고 계정을 지운 뒤 남지 않았는지 확인한다.','Remove-LocalGroupMember는 그룹 구성원을 제거하고, Remove-LocalUser는 계정을 지운다. 이름 대신 SID로 지워 같은 이름의 다른 계정을 지우지 않게 한다.','마지막 줄의 출력이 없다.',where=WPS),
 c("$f = @{ LogName='Security'; Id=4720,4722,4724,4726,4728,4729,\n  4732,4733,4738; StartTime=(Get-Date).AddMinutes(-10) }\nGet-WinEvent -FilterHashtable $f | Sort-Object RecordId |\n  Format-Table TimeCreated,Id,RecordId -AutoSize",'계정과 그룹 변경 기록을 순서대로 본다.','C03-07과 같은 형식이다. 4722(사용 설정)와 4724(암호 재설정)도 넣어 생기지 않았는지 확인한다.','아래 일곱 줄이 같은 초에 나온다. 4722와 4724는 없다.',where=WPS),
 code('TimeCreated            Id RecordId\n-----------            -- --------\n12/6/2026 8:28:31 PM 4728     2484\n12/6/2026 8:28:31 PM 4720     2485\n12/6/2026 8:28:31 PM 4738     2486\n12/6/2026 8:28:31 PM 4732     2487\n12/6/2026 8:28:31 PM 4733     2489\n12/6/2026 8:28:31 PM 4729     2491\n12/6/2026 8:28:31 PM 4726     2492'),
 table(['RecordId','이벤트','뜻'],[
 ['2484','4728','기본 그룹 None(RID 513)에 추가. 새 로컬 계정은 자동으로 들어간다'],
 ['2485','4720','계정 생성'],
 ['2486','4738','계정 속성 변경(생성 직후 초기값 기록)'],
 ['2487','4732','Administrators에 추가'],
 ['2489','4733','Administrators에서 제거'],
 ['2491','4729','None에서 제거(계정 삭제 때)'],
 ['2492','4726','계정 삭제']],[22,18,87]),
 p('-NoPassword로 만들었으므로 4724(암호 재설정)가 없다. 2장에서 victim을 만들 때와 다른 점이다. 4728·4729의 None은 워크그룹 PC에 있는 기본 전역 그룹이다. 도메인 그룹이 아니다.'),
 h('이벤트 뷰어에서 4720과 4732 읽기'),
 p('Security 필터의 Event IDs를 4720,4732로 바꾼다.'),
 screen('ev-4720','4720 · 계정 생성.'),
 screen('ev-4732','4732 · Administrators 구성원 추가.'),
 p('4732의 Member 영역에는 Security ID만 있고 Account Name은 -이다. 로컬 계정이 구성원이면 Account Name을 기록하지 않는다. 화면의 Security ID가 이름 대신 숫자로 보이는 것은 촬영 시점에 계정이 이미 지워졌기 때문이다. Group 영역은 BUILTIN\\Administrators이다. 계정 이름이 없는 기록은 SID로 이어 읽는다.'),
 fig('sid-chain','도식 3-3. 한 계정의 다섯 기록을 SID로 잇기.'),
 p('계정이 지워지면 이벤트 뷰어는 SID를 이름으로 바꾸지 못한다. 계정을 지운 뒤에 조사하면 4732의 Member는 SID 숫자로만 보인다. 4720의 New Account에 남은 이름과 SID를 짝지어 사건 노트에 적어 둔다.'),
 h('Discover에서 확인'),
 c('agent.name:"office-win01" and data.win.system.eventID:("4720"\n  or "4738" or "4732" or "4733" or "4726")','계정 생성·변경·그룹 변경·삭제 경보를 한 목록에서 본다.','괄호 안의 or로 이벤트 ID 다섯 개를 고른다.','20:28:33 전후의 다섯 건이 이번 실습이다. 2장에서 victim을 만들고 바꾼 기록도 함께 나온다.',where=DISC,prefix='Q'),
 screen('discover-account-group','계정과 그룹 변경 경보.'),
 screen('discover-4732-fields','4732 경보의 필드.',110),
 table(['이벤트','규칙','수준','설명'],[
 ['4720','60109','8','User account enabled or created'],
 ['4738','60110','8','User account changed'],
 ['4732 · 4733','60154','12','Administrators Group Changed'],
 ['4726','60111','8','User account disabled or deleted'],
 ['4728 · 4729','60160','5','Domain Users Group Changed']],[28,18,14,67]),
 p('Administrators 변경은 수준 12로 이 장의 실제 위험 가운데 가장 높다. 4732와 4733이 같은 초에 연달아 있으면 "넣었다가 바로 뺐다"는 뜻이다. 그 사이에 이 계정으로 한 일이 있는지 같은 시각대의 4624와 Sysmon 1을 찾는다. 이번 실습의 계정은 사용 안 함 상태여서 로그온 기록이 없다.'),
 p('60160의 설명은 Domain Users이지만 이 PC의 None 그룹 변경이다. Wazuh 규칙이 RID 513 그룹을 도메인 기준 이름으로 설명한다. 설명보다 data.win.eventdata.targetUserName(None)을 본다.'))

b.section('3.7  감사 정책 변경',
 p('감사 정책을 끄면 그 뒤의 행위가 기록되지 않는다. 침입자가 흔적을 줄이려 할 때 쓰는 방법이다. 그러나 정책을 바꾸는 행위 자체는 4719로 남는다. Logon 하위 범주의 성공 감사를 끄고 바로 다시 켠다.'),
 c("$logon = '{0CCE9215-69AE-11D9-BED3-505054503030}'\nauditpol.exe /set /subcategory:$logon /success:disable\nauditpol.exe /get /subcategory:$logon\nauditpol.exe /set /subcategory:$logon /success:enable\nauditpol.exe /get /subcategory:$logon",'Logon 성공 감사를 끄고 확인한 뒤 다시 켜고 확인한다.','하위 범주 이름은 Windows 표시 언어에 따라 다르다. GUID는 언어와 무관하다. {0CCE9215-…}는 Logon 하위 범주의 GUID이다. /success:disable은 성공 감사만 끄고 실패 감사는 그대로 둔다.','첫 번째 확인에서 Logon이 Failure, 두 번째에서 Success and Failure이다.',where=WPS),
 code('The command was successfully executed.\n\nCategory/Subcategory                      Setting\nLogon/Logoff\n  Logon                                   Failure\n\nThe command was successfully executed.\n\nCategory/Subcategory                      Setting\nLogon/Logoff\n  Logon                                   Success and Failure'),
 box('predict','성공 감사를 끈 동안 4624는 남지 않는다. 정책을 끈 기록과 다시 켠 기록은 남을까? 남는다면 몇 건일까?'),
 p('Security 필터의 Event IDs를 4719로 바꾼다. 같은 초에 두 건이 있다. 기록 번호가 작은 것이 끈 기록이다.'),
 screen('ev-4719','4719 · Success removed.'),
 table(['RecordId','Subcategory','Changes'],[
 ['2493','Logon','Success removed'],
 ['2494','Logon','Success added']],[30,40,57]),
 c('agent.name:"office-win01" and data.win.system.eventID:"4719"','감사 정책 변경 경보를 찾는다.','이벤트 ID 하나로 고른다.','규칙 60112(Windows Audit Policy changed, 수준 8) 두 건이 나온다.',where=DISC,prefix='Q'),
 screen('discover-4719-fields','4719 경보의 필드(Success added).',110),
 p('auditPolicyChanges가 Success removed인 경보 뒤에 Success added가 없으면 그 시각부터 해당 범주가 기록되지 않고 있다. 그 구간의 활동은 Security가 아닌 다른 기록(Sysmon, 방화벽, 다른 PC)에서 찾아야 한다.'),
 box('blind','감사 정책 변경 기록은 Audit Policy Change 하위 범주가 켜져 있어야 남는다. 침입자가 이 하위 범주부터 끄면 그 뒤의 변경은 4719로도 남지 않는다. 마지막 4719와 그 뒤 기록이 끊긴 시점을 함께 본다.'))

b.section('3.8  원상복구',
 p('이 장에서 만든 변수와 2장에서 만든 victim 계정을 지운다. 이벤트 로그는 조사 근거이므로 지우지 않는다. book2_ch03은 3.6에서 이미 지웠다.'),
 c('Remove-Variable cred\nGet-PSDrive B3 -ErrorAction SilentlyContinue','victim 자격 증명을 담은 변수를 지우고 드라이브가 없는지 확인한다.','Remove-Variable은 PowerShell 변수를 지운다. 관리자 PowerShell을 닫아도 지워진다.','출력이 없다.',where=WPS),
 c('Remove-LocalUser -Name victim\nGet-LocalUser | Format-Table Name,Enabled -AutoSize\nGet-LocalGroupMember -SID S-1-5-32-555','2장의 실습 계정 victim을 지우고 계정 목록과 Remote Desktop Users를 확인한다.','계정을 지우면 그 계정이 속한 그룹에서도 빠진다.','계정 목록에 victim이 없다. Remote Desktop Users는 출력이 없다.',where=WPS),
 code('Name               Enabled\n----               -------\nAdministrator        False\nDefaultAccount       False\nDocker                True\nGuest                False\nWDAGUtilityAccount   False'),
 p('책의 실행에서 victim을 지우자 4729(None에서 제거), 4733(Remote Desktop Users에서 제거), 4726(계정 삭제)이 같은 초에 남았다. 3.6의 삭제 순서와 같다.'),
 c('auditpol.exe /get /subcategory:"Logon","Logoff","Special Logon",\n  "User Account Management","Security Group Management",\n  "Audit Policy Change"\nGet-MpComputerStatus | Format-List RealTimeProtectionEnabled,IsTamperProtected','감사 정책과 Defender가 기준값과 같은지 확인한다.','첫 명령은 C03-02와 같다. Get-MpComputerStatus는 Defender의 상태를 출력한다.','감사 정책이 C03-02 출력과 같다. RealTimeProtectionEnabled와 IsTamperProtected가 True이다.',where=WPS),
 table(['점검 항목','확인'],[
 ['$cred 변수 없음 · B3 드라이브 없음',''],
 ['book2_ch03 · victim 계정 없음',''],
 ['Administrators = Administrator, Docker',''],
 ['Remote Desktop Users 비어 있음',''],
 ['감사 정책 = C03-02 값',''],
 ['Defender 실시간 보호 · 변조 방지 True','']],[90,37]))

b.section('3장 정리',
 h('핵심 정리'),ul(
 '4648은 로그온한 세션이 다른 계정의 자격 증명을 쓴 기록이다. Subject는 넣은 쪽, Account Whose Credentials Were Used는 쓴 계정이다. 같은 초의 4624 유형 3이 그 결과이다.',
 '4624는 인증 성공이다. 자원 접근 허용과 다르다. C$ 접근은 거부되었지만 4624는 남았다.',
 '4648은 경보가 되지 않았다. Discover에 없으면 Manager의 archives에서 찾아 "경보 없음"과 "수집 안 됨"을 구분한다.',
 '유형 9(NewCredentials)의 New Logon은 로컬 계정이다. 네트워크로 나갈 이름은 Network Account Name(targetOutboundUserName)에 있고 확인되지 않은 값이다.',
 '경보 수준은 규칙의 기본값이다. 92213(수준 15)은 PowerShell 시작과 Add-Type 컴파일에도 붙었다. Image와 TargetFilename으로 판단한다.',
 '계정 생성부터 삭제까지(4720·4738·4732·4733·4726)는 SID로 잇는다. 감사 정책 변경은 4719의 Success removed/added로 확인한다.'),
 h('확인 문제'),ol(
 '4648의 Subject는 Docker, Account Whose Credentials Were Used는 victim이다. 이 기록만으로 victim이 로그온에 성공했다고 할 수 있는가?',
 '4624 유형 3과 New Logon victim이 있다. victim이 C$의 파일을 읽었다고 보고서에 써도 되는가?',
 'Discover에서 4648이 검색되지 않는다. Windows에서 4648을 수집하지 못한 것인가? 무엇을 확인하는가?',
 '4624 유형 9의 New Logon이 Docker이다. 이 세션이 다른 PC에 접속할 때 쓰는 계정 이름은 어디에서 보는가?',
 '수준 15 경보 92213이 났다. TargetFilename이 사용자 임시 폴더의 __PSScriptPolicyTest_*.ps1이다. 어떻게 판단하는가?',
 '4732의 Member Account Name이 -이다. 추가된 계정이 무엇인지 어떻게 찾는가?'),
 h('확인 문제 해설'),ol(
 '할 수 없다. 4648은 자격 증명을 쓴 시도이다. 결과는 같은 시각의 4624(성공) 또는 4625(실패)로 확인한다.',
 '안 된다. 4624는 인증 성공이다. C03-05처럼 인증 뒤 공유 권한에서 거부될 수 있다. 파일 접근은 개체 접근 감사(5140·5145)나 다른 기록으로 확인한다.',
 '아니다. 4648과 일치하는 기본 규칙이 없어 경보가 되지 않는다. Manager의 archives에서 eventRecordID로 찾는다. 있으면 "경보 없음", 없으면 에이전트 수집 설정을 확인한다.',
 'Network Account Name과 Network Account Domain이다. Wazuh에서는 targetOutboundUserName과 targetOutboundDomainName이다.',
 'Image가 powershell.exe이면 PowerShell 시작 때의 실행 정책 확인 파일이다. 같은 시각에 PowerShell을 연 기록이 있는지 확인하고 정상으로 기록한다. 수준만으로 판단하지 않는다.',
 'Member Security ID(SID)를 4720의 New Account Security ID와 맞춘다. 계정이 지워졌으면 4720에 남은 이름과 SID를 쓴다.'),
 h('더 읽을거리'),
 p('4648 필드 설명이다. Subject와 Account Whose Credentials Were Used의 차이를 확인한다.'),link('Microsoft Learn · 4648(S): A logon was attempted using explicit credentials','https://learn.microsoft.com/previous-versions/windows/it-pro/windows-10/security/threat-protection/auditing/event-4648'),
 p('LogonUserW의 로그온 유형과 공급자 값이다. LOGON32_LOGON_NEW_CREDENTIALS의 설명을 읽는다.'),link('Microsoft Learn · LogonUserW function','https://learn.microsoft.com/windows/win32/api/winbase/nf-winbase-logonuserw'),
 p('4732와 4719 필드 설명이다.'),link('Microsoft Learn · 4732(S): A member was added to a security-enabled local group','https://learn.microsoft.com/previous-versions/windows/it-pro/windows-10/security/threat-protection/auditing/event-4732'),
 link('Microsoft Learn · 4719(S): System audit policy was changed','https://learn.microsoft.com/previous-versions/windows/it-pro/windows-10/security/threat-protection/auditing/event-4719'))

b.section('3장 참고 자료',
 h('[1] xOC Range Core 릴리스'),
 p('이 장의 실측에 쓴 Core 릴리스이다. 3장을 위해 Core를 바꾸지 않았다.'),
 link('xOC Range Core 릴리스 · '+RELEASE,'https://github.com/mrgrit/hack_ir_release/releases'),
 h('[2] auditpol'),
 link('Microsoft Learn · auditpol','https://learn.microsoft.com/windows-server/administration/windows-commands/auditpol'))

if __name__=='__main__':
    b.save()
