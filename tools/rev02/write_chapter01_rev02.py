"""REV02 chapter 1 (book 2). Book 1 REV05 layout and voice, rewritten for xOC Range Core with the
Windows practice PC (xocrange ADR 0021). Every output quoted here was measured on the xoc-core VM
(192.168.0.37, 2026-12-05). editorial/rev02/chapter01-plan.md holds the plan and the style rules."""
from rev02_common import *
b=Chapter(1,'Windows 실습 PC와 이벤트 로그');c=b.command
fig=lambda name,cap:image(f'assets/figures/rev02/chapter01/{name}.png',cap)
screen=lambda name,cap,**kw:image(f'assets/screens/rev02/chapter01/{name}.png',cap,**kw)
from chapter01_measured import *   # measured outputs and the release file name (filled after measuring)
CORE='Core VM · ccc 터미널';SIEM='siem 컨테이너 · 셸';HOST='독자 PC · 관리자 PowerShell';WPS='Windows 실습 PC · 관리자 PowerShell';DISC='독자 PC · Discover'

b.section('Windows 침해 탐지와\n통합 보안관제',p('해킹·침해대응 실무 with Wazuh · 2권'),p('전두용 지음'),kind='cover',level='chapter')

b.section('머리말',
 p('1권에서는 웹 요청과 Linux 시스템의 인증·명령·파일 기록으로 침투 흔적을 조사했다. 2권의 조사 대상은 Windows PC이다. 로그온, 프로세스 실행, 서비스와 예약 작업, PowerShell, 보호 기능의 기록을 같은 방법으로 읽는다. 뒤쪽 장에서는 취약점·보안 설정·네트워크 경보를 묶어 대응 순서를 정한다.'),
 p('방법은 1권과 같다. 공격을 직접 실행하고, 그 공격이 남긴 기록을 원본과 Wazuh 경보에서 찾는다. 경보는 기록이 탐지 규칙과 일치했다는 뜻이다. 공격이 성공했는지는 원본 이벤트, 프로세스, 계정과 파일의 변경을 대조해야 알 수 있다.'),
 p('Windows 이벤트는 숫자 하나로 구분되지 않는다. 같은 이벤트 ID라도 채널과 공급자가 다르면 뜻이 다르다. 그래서 이 책은 이벤트를 읽을 때마다 컴퓨터 이름, 채널, 이벤트 ID, 기록 번호(EventRecordID), 시각을 함께 적는다.'),
 h('누구를 위한 책인가'),
 p('1권을 마쳤거나 Linux 터미널과 Wazuh 검색에 익숙한 독자를 기준으로 한다. Windows 관리 경험은 요구하지 않는다. PowerShell 명령은 처음 나올 때 목적과 구문을 설명한다. 2권을 마치면 독자는 다음을 할 수 있다.'),
 ul('Windows의 보안 이벤트와 Sysmon 이벤트에서 계정·프로세스·시각을 읽고 원본과 경보를 대조한다.','로그온, 지속화, PowerShell 악용, 로그 삭제를 실습 환경에서 재현하고 그 흔적이 남는 위치를 설명한다.','여러 출처의 경보를 묶어 사건의 순서와 대응 우선순위를 정한다.'),
 p('2026년 12월  전두용'),brk=True,level='chapter')

b.section('일러두기',
 h('실습 환경'),
 table(['항목','기준'],[
 ['PC','Windows PC + VMware Workstation Pro'],
 ['Core VM','Ubuntu Server 26.04 LTS · x86_64 · 메모리 16GB · CPU 8개 · 디스크 150GB'],
 ['xOC Range Core','기준 커밋 '+CORE_COMMIT[:7]+' (1.1에서 업데이트)'],
 ['Wazuh','Manager·Indexer·Dashboard 4.14.10'],
 ['Windows 실습 PC','Windows 11 Enterprise 평가판 · Core 안의 컨테이너(1.4에서 설치)'],
 ['센서','Wazuh 에이전트 4.14.10 · Sysmon(Microsoft Sysinternals)']],[32,95]),
 p('1권의 Core를 그대로 쓴다. Core가 없으면 부록 A에서 설치한 뒤 1.1로 돌아온다. Windows 실습 PC는 Core VM 안에서 실행되므로 Core VM에 중첩 가상화를 켜야 한다(1.3).'),
 h('상자'),
 table(['상자','쓰임'],[
 ['먼저 예측','결과를 보기 전에 예상을 적는다. 예상과 결과의 차이가 다음에 확인할 대상이다.'],
 ['보이지 않는 것','해당 실습에서 기록되지 않거나 수집되지 않는 부분.'],
 ['현장 노트','실무 환경에서 같은 작업을 할 때 따르는 기준.']],[32,95]),
 h('명령 읽는 법'),
 p('명령 블록에는 번호와 실행 위치가 붙어 있다. **목적**, 입력, **구문**, **확인** 순서로 읽는다. 여러 줄로 된 블록은 한 줄씩 입력하고 결과를 읽은 뒤 다음 줄로 넘어간다. Linux 셸에서 줄 끝의 역슬래시(\\), PowerShell에서 줄 끝의 백틱(`)은 다음 줄까지 하나의 명령이라는 뜻이다. 번호 앞 글자 C는 명령, Q는 Wazuh 검색 쿼리이다. 복사용 파일은 책 저장소의 examples/rev02/<장> 디렉터리에 블록 번호와 같은 이름으로 있다.'),
 link('책 원고와 복사용 예제','https://github.com/mrgrit/hack_ir_with_wazuh_book_2'),
 table(['실행 위치 표기','뜻'],[
 [CORE,'Core를 설치한 Ubuntu VM의 터미널'],
 [SIEM,'docker exec -it로 들어간 Wazuh Manager 컨테이너의 셸'],
 [WPS,'Windows 화면에서 관리자 권한으로 연 Windows PowerShell'],
 [HOST,'Core VM을 실행하는 독자의 Windows PC'],
 [DISC,'독자 PC 브라우저의 Wazuh Discover']],[52,75]),
 h('예시값'),
 table(['항목','본문 예시'],[
 ['Core VM 주소','192.168.0.37'],
 ['Core 관리 화면','https://192.168.0.37/core/'],
 ['Wazuh 화면','https://192.168.0.37/siem/'],
 ['Windows 컴퓨터 이름','OFFICE-WIN01'],
 ['Wazuh 에이전트 이름','office-win01']],[40,87]),
 p('입력할 때는 자신의 값으로 바꾼다. 기록 번호·시각·프로세스 ID는 실행할 때마다 다르다. 책의 값은 2026년 12월 5일 실습 환경에서 측정했다. Core와 Wazuh의 원본 기록은 UTC로, Windows 화면과 Discover는 한국 표준시(UTC+9)로 표시된다.'),
 brk=True,level='chapter')

b.section('목차',
 table(['장','제목'],[
 ['1','Windows 실습 PC와 이벤트 로그'],
 ['2','로그온 실패와 원격 접속'],
 ['3','자격증명과 계정 권한의 변화'],
 ['4','서비스와 작업을 이용한 지속화'],
 ['5','PowerShell과 정상 프로그램 악용'],
 ['6','자격증명 접근과 외부 통신'],
 ['7','로그 삭제와 보호 기능의 대응'],
 ['8','취약점과 보안 설정의 우선순위'],
 ['9','호스트 이상과 파일 판정'],
 ['10','수집 장애와 자동 대응'],
 ['11','네트워크 경보와 일일 관제'],
 ['12','장기 로그의 피벗과 집계'],
 ['13','시간 흐름과 위험도 평가'],
 ['부록','A Core 설치 · B Windows 실습 PC 문제 해결 · C 필드·검색·점검표']],[14,113]),
 brk=True,level='chapter')

b.section('1장  Windows 실습 PC와 이벤트 로그',
 p('이 장에서는 Core에 Windows 실습 PC를 추가한다. 설치가 끝나면 Windows가 남긴 이벤트 한 건을 Windows 원본, Wazuh Manager, Discover에서 차례로 찾는다. 이 경로를 한 번 확인해 두면 이후 장에서 경보가 없을 때 어느 구간을 점검할지 정할 수 있다.'),
 h('학습 목표'),ul('Core 안에서 Windows 실습 PC가 실행되는 구조와 네트워크 위치를 설명한다.','설치 스크립트로 Windows 실습 PC를 추가하고 Wazuh 에이전트의 연결을 확인한다.','Windows 이벤트 한 건의 채널·이벤트 ID·기록 번호를 읽고 같은 기록을 Wazuh에서 찾는다.'),
 fig('roadmap','도식 1-1. 1장 학습 순서.'),
 h('준비와 완료 기준'),
 table(['항목','내용'],[
 ['실행 위치','독자 PC의 VMware·브라우저·PowerShell, Core VM의 터미널, Windows 실습 PC의 PowerShell'],
 ['선행 조건','1권의 Core가 동작하고 업무용 PC(office-pc)가 설치되어 있다. Core VM의 /var/lib 아래에 60GB 이상 여유가 있다.'],
 ['소요 시간','Windows 설치에 약 30분(인터넷 속도에 따라 다르다)'],
 ['완료 기준','1.10의 완료 점검표를 모두 채운다.'],
 ['결과가 다를 때','부록 B의 증상별 확인 순서를 따른다.']],[29,98]),
 brk=True,level='chapter')

b.section('1.1  시작 전 점검',
 p('Windows 실습 PC는 Core의 업무망에 붙고, 로그는 Core의 Wazuh Manager로 보낸다. 그래서 Core가 먼저 정상이어야 한다. 1권을 마친 Core라면 아래 점검과 업데이트만 하면 된다.'),
 table(['현재 상태','진행'],[
 ['1권의 Core가 있다','이 절의 점검과 업데이트를 한다.'],
 ['Core가 없다','부록 A에서 Core를 설치한 뒤 이 절로 돌아온다.'],
 ['Windows 실습 PC가 이미 있다','1.5의 확인부터 한다.']],[45,82]),
 c('sudo xoc --version\nsudo xoc module list\nsystemctl is-active xocrange-core','Core의 버전, 설치된 모듈, 관리 서비스의 상태를 확인한다.','module list는 설치에 선택된 모듈과 현재 설치본(release)의 위치를 JSON으로 출력한다. systemctl is-active는 서비스가 실행 중이면 active를 출력한다.','xoc 0.1.0, selected에 office-pc·siem·web-terminal이 있고 마지막 줄이 active이다. office-pc가 없으면 sudo xoc module add office-pc로 추가한다.'),
 p('다음으로 Wazuh Manager에 연결된 에이전트를 확인한다. Manager는 siem 컨테이너 안에서 실행된다. 1권과 같이 컨테이너 셸로 들어가 명령을 실행하고 exit로 나온다.'),
 c('sudo docker exec -it \\\n  xoc-core-security-path-siem-1 /bin/bash','Wazuh Manager 컨테이너의 셸로 들어간다.','docker exec는 실행 중인 컨테이너 안에서 명령을 실행한다. -i는 입력을 연결하고 -t는 터미널을 할당한다.','프롬프트가 컨테이너 셸로 바뀐다.'),
 c('/var/ossec/bin/agent_control -l\nexit','Manager에 등록된 에이전트와 연결 상태를 확인한다.','agent_control -l은 등록된 에이전트의 ID·이름·주소·상태를 출력한다.','ID 000(Manager 자신)과 ID 001 office-pc01이 Active이다. Windows를 설치하기 전이므로 office-win01은 아직 없다.',where=SIEM),
 h('Core 업데이트'),
 p('Windows 실습 PC 설치 명령 xoc windows와 Windows의 시계 설정은 '+RELEASE+' 판에 들어 있다. 1권을 마친 Core에는 이 명령이 없으므로 Core를 업데이트한다. 업데이트 파일은 릴리스 파일로 받는다. 릴리스 파일은 Core 소스의 한 커밋을 묶은 압축 파일(.tar.gz)과 그 SHA-256 값을 적은 파일(.sha256)이다. 같은 커밋에서는 항상 같은 파일이 만들어지므로 SHA-256 값으로 받은 파일이 책과 같은지 확인할 수 있다.'),
 table(['항목','값'],[
 ['릴리스 저장소','github.com/mrgrit/xocrange-release'],
 ['파일 이름',RELEASE+'.tar.gz'],
 ['SHA-256',RELEASE_SHA]],[30,97]),
 c('mkdir -p ~/xoc-release && cd ~/xoc-release\nV='+RELEASE+'\nU=https://github.com/mrgrit/xocrange-release/\\\nreleases/download/'+RELEASE_TAG+'\ncurl -fLO $U/$V.tar.gz\ncurl -fLO $U/$V.tar.gz.sha256','릴리스 파일과 SHA-256 파일을 받는다.','V와 U는 파일 이름과 주소를 담는 셸 변수이다. curl의 -f는 서버 오류를 실패로 처리하고, -L은 GitHub의 이동 응답을 따라가며, -O는 주소의 파일 이름으로 저장한다.','~/xoc-release에 두 파일이 생긴다. ls -l로 .tar.gz의 크기가 0이 아닌지 본다.'),
 c('sha256sum -c $V.tar.gz.sha256\ntar -xzf $V.tar.gz\nsudo xoc update --source "$PWD/$V"','받은 파일을 검증하고 풀어서 Core를 업데이트한다.','sha256sum -c는 파일의 해시를 .sha256 파일의 값과 비교한다. tar -xzf는 gzip 압축 파일을 푼다. xoc update --source는 지정한 디렉터리의 소스로 설치본을 새로 만들고, 실패하면 이전 설치본으로 되돌린다.','첫 줄은 '+RELEASE+'.tar.gz: OK이다. OK가 아니면 풀지 말고 다시 받는다. 업데이트가 끝나면 status가 installed인 JSON이 나온다. 업데이트 중에는 Core의 서비스가 다시 시작되므로 Core 화면과 Wazuh가 몇 분 동안 응답하지 않는다.'),
 box('field','업데이트는 설치 전 상태를 /var/lib/xocrange/backups/에 저장한 뒤 진행한다. 그래도 큰 작업 전에는 VMware 스냅샷을 먼저 만든다. 업데이트가 끝나면 C01-01과 C01-03을 다시 실행해 같은 결과가 나오는지 확인한다.'))

b.section('1.2  Windows 실습 PC는 어디에 놓이는가',
 p('Windows 실습 PC는 별도의 VMware VM이 아니다. Core VM 안의 Docker 컨테이너 xoc-windows01이 QEMU와 KVM으로 Windows 가상머신을 실행한다. KVM(Kernel-based Virtual Machine)은 Linux 커널의 하드웨어 가상화 기능이다. QEMU는 그 위에서 가상 하드웨어를 만들어 운영체제를 실행한다.'),
 fig('placement','도식 1-2. Windows 실습 PC가 실행되는 위치.'),
 p('Core VM 자체가 VMware 위의 가상머신이므로 그 안에서 다시 가상머신을 실행하려면 중첩 가상화(nested virtualization)가 필요하다. 이 설정은 1.3에서 켠다.'),
 h('이름과 주소'),
 p('같은 Windows 실습 PC를 계층마다 다른 이름으로 부른다. 조사할 때는 어느 계층의 이름인지 구분한다.'),
 table(['계층','이름·주소','어디에서 보이는가'],[
 ['Docker 컨테이너','xoc-windows01','Core VM의 docker ps'],
 ['업무망 주소','10.20.70.10','방화벽·IPS 로그, 다른 업무망 장비'],
 ['Windows 컴퓨터 이름','OFFICE-WIN01','Windows 이벤트의 Computer 필드'],
 ['Windows 안의 주소','172.30.70.2','Windows의 ipconfig'],
 ['Wazuh 에이전트','office-win01 (ID 002)','Wazuh 경보의 agent.name'],
 ['Windows 계정','Docker (관리자)','이벤트의 계정 필드']],[34,40,53]),
 p('Windows는 컨테이너가 만든 내부 주소 172.30.70.2를 쓰고, 컨테이너가 이 주소를 업무망 주소 10.20.70.10으로 변환(NAT)한다. 그래서 Windows 안에서 본 주소와 Core의 보안 장비가 본 주소가 다르다.'),
 h('업무망에서의 위치'),
 p('업무망(10.20.70.0/24)은 1권 8장의 업무용 PC office-pc01(10.20.70.21)이 있는 망이다. 업무망의 기본 경로는 IPS(10.20.70.1)이다. Windows의 Wazuh 에이전트는 IPS를 거쳐 DMZ의 Wazuh Manager(10.20.32.100) 1514번 포트로 로그를 보낸다. Windows 화면은 웹 터미널이 방화벽을 거쳐 Windows의 8006번 포트로 중계한다.'),
 fig('networks','도식 1-3. Windows 실습 PC의 두 가지 통신.'),
 p('업무망에서는 인터넷으로 나갈 수 없다. 그래서 Windows 설치 파일을 받는 동안만 컨테이너를 Docker 기본 브리지에 두고, 설치가 끝나면 업무망으로 옮긴다(1.4의 6~8단계).'),
 box('blind','Windows 업데이트와 Microsoft Defender의 정의 업데이트는 동작하지 않는다. 업무망에 인터넷이 없기 때문이다. Defender의 탐지 결과는 설치 시점의 정의 파일 기준이다.'))

b.section('1.3  중첩 가상화 켜기',
 p('Core VM에서 KVM을 쓰려면 VMware가 Core VM에 가상화 기능(Intel VT-x 또는 AMD-V)을 넘겨주어야 한다. 독자 PC의 Windows에서 Hyper-V 기반 기능이 켜져 있으면 VMware가 이 기능을 넘겨주지 못한다. 그래서 독자 PC와 VMware를 먼저 설정한 뒤 Core VM에서 확인한다.'),
 h('독자 PC'),
 table(['설정','위치','값'],[
 ['메모리 무결성','Windows 보안 → 장치 보안 → 코어 격리 세부 정보','끔'],
 ['하이퍼바이저 실행','관리자 PowerShell의 bcdedit','off'],
 ['VMware 프로세서','VM Settings → Processors','Virtualize Intel VT-x/EPT or AMD-V/RVI 선택']],[30,60,37]),
 p('메모리 무결성을 끄고 아래 명령을 실행한 뒤 독자 PC를 다시 시작한다. 그다음 Core VM을 끈 상태에서 VMware의 프로세서 설정을 바꾼다.'),
 c('bcdedit /set hypervisorlaunchtype off','독자 PC의 Windows가 부팅할 때 Hyper-V 하이퍼바이저를 실행하지 않게 한다.','bcdedit는 Windows 부팅 구성 데이터를 바꾸는 명령이다. hypervisorlaunchtype을 off로 하면 다음 부팅부터 하이퍼바이저가 실행되지 않는다.','작업을 완료했습니다(The operation completed successfully)가 출력된다. 바뀐 값은 다시 시작한 뒤 적용된다.',where=HOST),
 box('field','하이퍼바이저를 끄면 WSL 2, Windows Sandbox, Docker Desktop처럼 Hyper-V를 쓰는 기능이 동작하지 않는다. 되돌리려면 bcdedit /set hypervisorlaunchtype auto를 실행하고 다시 시작한다.'),
 p('설정이 맞지 않으면 VMware가 Core VM을 켤 때 경고를 띄운다. 아래 두 문구가 나오면 독자 PC 설정부터 다시 확인한다.'),
 table(['VMware 메시지','원인'],[
 ['Virtualized Intel VT-x/EPT is not supported on this platform.','독자 PC에서 하이퍼바이저나 메모리 무결성이 켜져 있다.'],
 ["Module 'HV' power on failed.",'같은 원인으로 VM 전원을 켜지 못했다.']],[70,57]),
 h('Core VM에서 확인'),
 c('ls -l /dev/kvm\nlscpu | grep Virtualization\nlsmod | grep kvm','Core VM에서 KVM을 쓸 수 있는지 확인한다.','/dev/kvm은 KVM 장치 파일이다. lscpu는 CPU 정보를, lsmod는 적재된 커널 모듈을 출력한다.','/dev/kvm이 문자 장치(crw-rw----, 그룹 kvm)로 있고 Virtualization이 VT-x이다. lsmod에 kvm_intel과 kvm이 있다. AMD CPU에서는 AMD-V와 kvm_amd가 나온다.'),
 box('predict','/dev/kvm이 없으면 1.4의 설치 스크립트는 어느 단계에서 멈출까? 1.4의 단계 표를 보기 전에 예상을 적는다.'))

b.section('1.4  Windows 설치하기',
 p('설치는 명령 하나로 진행한다. sudo xoc windows install은 Core 설치본에 들어 있는 스크립트를 실행한다. 스크립트는 아래 아홉 단계를 차례로 진행하고, 이미 끝난 단계는 건너뛴다. 중간에 멈추면 원인을 고친 뒤 같은 명령을 다시 실행한다.'),
 table(['단계','하는 일'],[
 ['1 Preflight','/dev/kvm, 업무망, Manager 실행, 디스크(60GB)와 메모리 여유를 확인한다.'],
 ['2 Image','버전을 고정한 dockurr/windows 이미지를 받는다.'],
 ['3 Agent key','Core가 office-win01의 에이전트 키를 발급한다. 원격 등록은 꺼져 있다.'],
 ['4 MSI · Sysmon','Wazuh 에이전트 설치 파일(SHA-512 확인)과 Sysmon을 받는다.'],
 ['5 OEM files','Windows 설치 마지막에 한 번 실행할 setup.ps1을 만든다.'],
 ['6 Container','컨테이너를 Docker 기본 브리지에서 시작한다.'],
 ['7 Waiting','Windows 평가판을 Microsoft에서 받아 무인 설치한다(20~40분).'],
 ['8 Office network','업무망 10.20.70.10으로 옮기고 기본 경로를 IPS로 정한다.'],
 ['9 Agent','에이전트가 Manager에 연결되어 Active가 될 때까지 기다린다.']],[30,97]),
 p('5단계의 setup.ps1은 Windows 안에서 에이전트 설치, Sysmon 설치(Microsoft 서명 확인), PowerShell 스크립트 블록 로깅 설정, 수집 채널 추가, 시계와 시간대 설정, 컴퓨터 이름 변경을 한다. 각 항목은 이 장과 이후 장에서 확인한다.'),
 box('field','Windows 설치 파일과 Sysmon은 설치할 때마다 Microsoft 서버에서 받는다. 설치 명령을 실행하는 사람이 Microsoft 평가판 사용 조건과 Sysinternals 사용 조건에 동의하는 것이다. 평가판은 90일 동안 쓸 수 있고, 지나면 다시 설치한다. 다시 설치하면 Windows 안의 기록은 사라진다.'),
 c('sudo xoc windows install','Windows 실습 PC를 설치하고 업무망에 연결한다.','xoc windows는 install·status·remove를 받는다. install은 위 아홉 단계를 실행하고 각 단계 앞에 UTC 시각과 단계 번호를 출력한다.','마지막 줄이 Windows practice PC is ready.이다. 7단계에서 20~40분을 기다린다. 이 동안 터미널을 닫지 않는다.'),
 p('설치 출력의 주요 부분이다. 시각은 UTC이다.'),
 code(WIN_INSTALL_OUTPUT),
 p('7단계 끝의 대괄호 줄은 Windows 안에서 setup.ps1이 남긴 기록이다. Sysmon64.exe의 서명이 Valid이고, 에이전트가 읽을 채널(localfile)이 일곱 개 등록된 것을 확인한다. 측정한 환경에서는 6단계 시작(13:09:45)부터 준비 완료까지 약 29분이 걸렸다.'),
 p('설치가 진행되는 동안 다른 터미널에서 진행 상태를 볼 수 있다.'),
 c('sudo xoc windows status','Windows 컨테이너, 네트워크, 설치 상태, 에이전트를 한 번에 확인한다.','status는 컨테이너 상태, 연결된 Docker 네트워크, 기본 경로, 설치 완료 여부(setup), 에이전트 줄을 출력한다.','설치 중에는 setup: in progress, 끝나면 setup: done이다. 설치가 끝난 뒤의 기준값은 1.5에서 본다.'))

b.section('1.5  설치 결과 확인',
 p('설치가 끝나면 세 곳에서 결과를 확인한다. Core에서는 컨테이너와 네트워크를, Manager에서는 에이전트 연결을, Discover에서는 Windows가 보낸 첫 경보를 본다.'),
 c('sudo xoc windows status','설치가 끝난 Windows 실습 PC의 상태를 기록한다.','1.4에서 설치 중에 실행한 상태 확인 명령과 같다.','아래와 같이 업무망(office)에 연결되어 있고 기본 경로가 10.20.70.1이다. 에이전트 줄이 Active이다.'),
 code(WIN_STATUS_OUTPUT),
 table(['출력 줄','읽는 기준'],[
 ['xoc-windows01  Up …','컨테이너가 실행 중이다.'],
 ['networks','xoc-core-security-path_office 하나만 있다. bridge가 남아 있으면 8단계가 끝나지 않았다.'],
 ['default via 10.20.70.1','기본 경로가 IPS이다.'],
 ['setup: done','Windows 안의 setup.ps1이 끝났다.'],
 ['ID: 002, … Active','에이전트가 Manager에 연결되어 있다.']],[44,83]),
 p('Manager에서도 에이전트 목록을 다시 본다. C01-02로 siem 컨테이너에 들어가 C01-03을 실행한다.'),
 code('   ID: 000, Name: xoc-manager (server), IP: 127.0.0.1, Active/Local\n   ID: 001, Name: office-pc01, IP: any, Active\n   ID: 002, Name: office-win01, IP: any, Active'),
 p('IP가 any인 것은 에이전트를 등록할 때 주소를 고정하지 않았다는 뜻이다. 연결 주소가 아니다. Active는 Manager가 이 에이전트의 연결 신호를 받고 있다는 뜻이며, 모든 채널의 로그가 도착한다는 보장은 아니다. 채널별 도착은 1.9에서 확인한다.'),
 h('Discover에서 첫 경보 찾기'),
 p('Core 화면 왼쪽 메뉴의 SIEM으로 Wazuh에 들어가 Discover를 연다. 데이터 보기(index pattern)는 wazuh-alerts-*, 기간은 Last 24 hours로 둔다.'),
 c('agent.name: "office-win01"','Windows 실습 PC에서 온 경보만 고른다.','DQL에서 콜론(:)은 필드와 값을 잇고, 큰따옴표는 값을 문자열 그대로 비교하게 한다.',WIN_FIRST_ALERT_RESULT,where=DISC,prefix='Q'),
 screen('discover-office-win01','화면 1-1. agent.name: "office-win01" 검색 결과. 설치 뒤 시간이 지나면 60642(Software protection service scheduled successfully) 같은 주기 작업 경보가 계속 쌓인다.',role='screenshot'),
 p('측정한 환경에서 설치 직후 아무 작업도 하지 않은 35분 동안(13:38~14:13 UTC) 경보는 98건, 수준 3~12였다. 많이 나온 규칙은 다음과 같다.'),
 WIN_FIRST_ALERTS,
 box('blind','Windows가 남기는 이벤트 대부분은 경보가 되지 않는다. Wazuh 기본 규칙과 일치하지 않거나 수준이 0인 이벤트는 Manager가 받아도 경보 색인에 들어가지 않는다. 그래서 경보 수로 수집 여부를 판단하지 않는다. 받은 기록 전체는 1.9의 archives에서 확인한다.'))

# ---- 1.6~1.9 (measured Windows outputs) are in chapter01_windows_rev02.py ----
from chapter01_windows_rev02 import windows_sections
windows_sections(b,c)

b.section('1.10  기준 상태 남기기',
 p('이후 장의 실습은 Windows의 계정·서비스·레지스트리·로그를 바꾼다. 바뀐 것을 찾고 되돌리려면 바뀌기 전의 상태를 남겨 두어야 한다.'),
 h('Windows 디스크와 스냅샷'),
 p('Windows 실습 PC의 디스크는 Core VM의 /var/lib/xoc-windows에 있다. 설치 직후 측정한 크기는 11GB이다. sudo xoc windows remove는 컨테이너만 지우고 이 디스크는 남긴다. 다시 install을 실행하면 같은 디스크로 Windows를 켠다. 따라서 Windows 상태를 되돌리는 방법은 Core VM의 스냅샷이다.'),
 table(['스냅샷','시점','되돌아갈 때'],[
 ['xoc-ready','1권 1.8 · Core 설치 직후','Core 설치 직후로 되돌릴 때'],
 ['windows-ready','이 절 · Windows 실습 PC 확인 직후','2권 실습으로 바뀐 Windows를 되돌릴 때']],[28,48,51]),
 p('Core VM을 정상 종료한 뒤 VMware에서 windows-ready 스냅샷을 만든다. Windows 컨테이너는 종료 대기 시간 120초, 재시작 정책 unless-stopped로 만들어져 있다. Core VM이 꺼질 때 Docker가 컨테이너에 종료 신호를 보내면 컨테이너가 Windows를 정상 종료한다. Core VM이 켜지면 Docker가 컨테이너를 다시 시작한다.'),
 c('sudo shutdown -h now','스냅샷을 만들기 위해 Core VM을 정상 종료한다.','shutdown -h now는 지금 바로 종료 절차를 시작한다. 실행 중인 서비스와 컨테이너를 멈춘 뒤 전원을 끈다. 측정한 환경에서 Windows 컨테이너가 멈추는 데 약 9초가 걸렸다.','SSH 연결이 끊기고 VMware에서 VM이 꺼진 상태로 바뀐다.'),
 c('sudo xoc windows status','스냅샷을 만들고 Core VM을 다시 켠 뒤 Windows 실습 PC가 돌아왔는지 확인한다.','1.5의 상태 확인과 같다.','에이전트 줄이 Active이다. 측정한 환경에서 컨테이너가 시작되고 약 30초 뒤에 에이전트가 Manager에 다시 연결되었다. Disconnected이면 1분 뒤 다시 실행한다.'),
 box('field','스냅샷으로 되돌리면 그 이후 Manager와 Indexer에 저장된 기록도 함께 사라진다. 조사에 필요한 기록과 메모는 되돌리기 전에 독자 PC로 옮긴다.'),
 h('사건 노트'),
 p('1권의 사건 노트에 Windows 실습 PC의 기준값을 더한다. 이후 장에서 기록 번호와 시각을 대조할 때 이 값이 출발점이 된다. 양식은 examples/rev02/chapter01/casebook.txt에 있다.'),
 h('완료 점검표'),
 table(['완료 조건','직접 기록'],[
 ['/dev/kvm 있음 · Virtualization VT-x(또는 AMD-V)',''],
 ['Windows practice PC is ready. · 설치 시각(UTC)',''],
 ['networks office · default via 10.20.70.1 · setup done',''],
 ['office-win01 Active (ID)',''],
 ['Windows 화면 열림 · OFFICE-WIN01 · Korea Standard Time',''],
 ['4624 한 건의 EventRecordID · 시각',''],
 ['같은 기록을 archives.json에서 찾음',''],
 ['windows-ready 스냅샷','']],[85,42]),
 p('확인하지 못한 항목은 부록 B의 해당 절을 따른다.'))

b.section('1장 정리',
 h('핵심 정리'),ul(
 'Windows 실습 PC는 Core VM 안의 컨테이너 xoc-windows01이 QEMU/KVM으로 실행하는 Windows 11 평가판이다. Core VM에 중첩 가상화가 필요하다.',
 '같은 PC를 컨테이너(xoc-windows01), 업무망 주소(10.20.70.10), 컴퓨터 이름(OFFICE-WIN01), 에이전트(office-win01)로 부른다. 조사할 때는 어느 계층의 이름인지 구분한다.',
 'Windows 이벤트는 컴퓨터·채널·이벤트 ID·기록 번호(EventRecordID)·시각으로 식별한다. 이벤트 ID만으로는 같은 기록인지 알 수 없다.',
 'Manager는 받은 기록 전체를 archives.json에, 규칙과 일치한 기록만 alerts.json에 쓴다. Discover의 wazuh-alerts-*에는 경보만 있으므로 경보가 없다고 수집되지 않은 것은 아니다.'),
 h('확인 문제'),ol(
 'Windows 이벤트의 Computer는 OFFICE-WIN01이고 Wazuh 경보의 agent.name은 office-win01이다. 다른 장비라고 판단해도 되는가? 무엇을 더 확인하는가?',
 'Security 4624 한 건이 Windows에는 있는데 Discover에서 찾을 수 없다. 수집 실패라고 결론 내리기 전에 확인할 곳은 어디인가?',
 'Sysmon 이벤트 1의 System 영역 ProcessID와 EventData의 ProcessId가 다르다. 새로 실행된 프로그램을 조사할 때 어느 값을 쓰는가?',
 'sudo xoc windows status의 networks에 bridge가 남아 있다. 설치의 어느 단계가 끝나지 않았는가?'),
 h('확인 문제 해설'),ol(
 '판단하면 안 된다. 컴퓨터 이름과 에이전트 이름은 다른 계층의 이름이다. 채널·기록 번호·시각을 원본과 경보에서 함께 대조한다.',
 'Manager의 archives.json이다. 받은 기록이 규칙과 일치하지 않으면 경보가 되지 않는다. archives에도 없으면 에이전트의 ossec.conf 채널과 ossec.log를 확인한다(도식 1-6).',
 'EventData의 ProcessId이다. System의 ProcessID는 이벤트를 기록한 Sysmon 프로세스의 ID이다. PID는 재사용되므로 ProcessGuid와 시각도 함께 적는다.',
 '8단계(업무망 이동)이다. 설치 명령을 다시 실행하면 끝난 단계를 건너뛰고 8단계부터 진행한다.'),
 h('더 읽을거리'),
 p('Microsoft 문서의 이벤트 4624 설명이다. 로그온 유형별 의미와 필드 목록을 1.7의 XML과 대조해 읽는다.'),link('Microsoft Learn · 4624(S): An account was successfully logged on','https://learn.microsoft.com/previous-versions/windows/it-pro/windows-10/security/threat-protection/auditing/event-4624'),
 p('Sysmon의 이벤트 종류와 설정 파일 형식이다. 이벤트 1의 필드를 확인한다.'),link('Microsoft Learn · Sysmon','https://learn.microsoft.com/sysinternals/downloads/sysmon'),
 p('Wazuh 에이전트가 Windows 이벤트 채널을 읽는 설정(localfile, eventchannel)이다.'),link('Wazuh · Windows event channel','https://documentation.wazuh.com/current/user-manual/capabilities/log-data-collection/configuration.html'))

b.section('1장 참고 자료',
 h('[1] xOC Range Core 기준 소스'),
 p('Windows 실습 PC 설치 스크립트 scripts/office-win.sh와 설계 기록 docs/adr/0021-windows-practice-pc.md가 이 커밋에 있다.'),
 link('xOC Range Core · 기준 커밋 '+CORE_COMMIT[:7],'https://github.com/mrgrit/xocrange/tree/'+CORE_COMMIT),
 h('[2] dockurr/windows'),
 p('Windows를 컨테이너 안의 QEMU/KVM으로 실행하는 공개 이미지이다. 설치 스크립트는 버전 6.06의 이미지 해시를 고정해 쓴다.'),
 link('dockur/windows','https://github.com/dockur/windows'),
 h('[3] Get-WinEvent'),
 link('Microsoft Learn · Get-WinEvent','https://learn.microsoft.com/powershell/module/microsoft.powershell.diagnostics/get-winevent'))

if __name__=='__main__':
    b.save()
    (ROOT/'examples/rev02/chapter01/casebook.txt').write_text('Windows 실습 PC 기준 상태 (1장)\nCore 커밋:\nWindows 설치 완료 시각(UTC):\n컨테이너: xoc-windows01\n업무망 주소: 10.20.70.10\n컴퓨터 이름: OFFICE-WIN01\n에이전트: office-win01 / ID:\nWindows 시간대:\n4624 기준 기록: EventRecordID / 시각(UTC) / 로그온 유형\nSysmon 1 기준 기록: EventRecordID / Image / ProcessId\n스냅샷: windows-ready\n','utf8')
