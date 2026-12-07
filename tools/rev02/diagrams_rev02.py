"""REV02 diagrams. Same drawing rules as book 1 REV05 (tools/diagrams_rev05.py there):
technical relationships only, never a fake application screen."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import math,os
ROOT=Path(__file__).resolve().parents[2]
FONT=next((f for f in ['/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc','C:/Windows/Fonts/NotoSansKR-VF.ttf','C:/Windows/Fonts/malgun.ttf'] if os.path.exists(f)),None)
_truetype=ImageFont.truetype
def _font(path,size,*a,**k):
    ft=_truetype(path,size,*a,**k)
    if str(path).endswith('-VF.ttf'):ft.set_variation_by_name('Regular')
    return ft
ImageFont.truetype=_font
INK='#202638';PAPER='#fffdf8';COLORS=['#e9dfd3','#dce7e4','#e1e3ef','#f3eee6']
class Figure:
    def __init__(self,height):self.im=Image.new('RGB',(1500,height),PAPER);self.draw=ImageDraw.Draw(self.im)
    def label(self,rect,text,size=43,align='center'):
        font=ImageFont.truetype(FONT,size);b=self.draw.multiline_textbbox((0,0),text,font=font,spacing=14,align=align)
        x0,y0,x1,y1=rect
        assert b[2]-b[0]<=x1-x0-28,(text,'width')
        assert b[3]-b[1]<=y1-y0-20,(text,'height')
        x=(x0+x1-b[2]+b[0])/2 if align=='center' else x0+24
        self.draw.multiline_text((x,(y0+y1-b[3]+b[1])/2-b[1]),text,font=font,spacing=14,align=align,fill=INK)
    def box(self,rect,text,color=0,size=43):self.draw.rectangle(rect,fill=COLORS[color],outline=INK,width=4);self.label(rect,text,size)
    def frame(self,rect,title,color=0,size=38,head=78):
        """Rectangle with its name in a band at the top; inner boxes go below the band."""
        x0,y0,x1,y1=rect;self.draw.rectangle(rect,fill=COLORS[color],outline=INK,width=4)
        self.label((x0,y0,x1,y0+head),title,size,align='left')
    def arrow(self,start,end,width=6):
        x,y=end;a=math.atan2(y-start[1],x-start[0]);self.draw.line((*start,x,y),fill=INK,width=width)
        self.draw.polygon([(x,y),(x-24*math.cos(a)+12*math.sin(a),y-24*math.sin(a)-12*math.cos(a)),(x-24*math.cos(a)-12*math.sin(a),y-24*math.sin(a)+12*math.cos(a))],fill=INK)
    def save(self,chapter,name):
        out=ROOT/f'assets/figures/rev02/chapter{chapter:02}';out.mkdir(parents=True,exist_ok=True);self.im.save(out/(name+'.png'))

def chapter01():
    # 1-1 learning order
    f=Figure(560)
    steps=[('1.1','Core 점검\n업데이트'),('1.2~1.5','중첩 가상화\nWindows 설치'),('1.6','Windows 화면\nPowerShell'),('1.7~1.10','이벤트 한 건\n원본과 경보')]
    for i,(a,b) in enumerate(steps):
        x=20+i*372;f.box((x,50,x+320,340),a+'\n\n'+b,i%3,40)
        if i<3:f.arrow((x+324,195),(x+368,195))
    f.label((20,380,1480,530),'Core가 없으면 부록 A에서 설치한 뒤 1.1로 돌아온다.',40);f.save(1,'roadmap')

    # 1-2 where the Windows PC runs (nested layers)
    f=Figure(1000)
    f.frame((30,30,1470,970),'독자의 PC · Windows · VMware Workstation Pro',3)
    f.frame((80,120,1420,930),'Core VM · Ubuntu Server 26.04 · 192.168.0.37',0)
    f.box((130,215,560,440),'Core 서비스 컨테이너\n방화벽 · IPS · WAF\nWazuh · 웹 터미널',1,34)
    f.box((130,480,560,880),'Docker\n\n/dev/kvm\n(중첩 가상화)',1,36)
    f.frame((620,215,1370,880),'컨테이너 xoc-windows01\n10.20.70.10 · 업무망',2,34,head=120)
    f.frame((670,370,1320,840),'QEMU/KVM 가상머신',3,34)
    f.box((715,460,1275,800),'Windows 11 Enterprise\n평가판\n\n컴퓨터 이름 OFFICE-WIN01\nWazuh 에이전트 office-win01',0,34)
    f.arrow((565,680),(665,680))
    f.save(1,'placement')

    # 1-3 two flows on the lab networks
    f=Figure(900)
    f.label((20,20,1480,100),'화면: 웹 터미널이 방화벽을 거쳐 Windows의 8006번으로 간다',36)
    row=[('웹 터미널\n10.20.30.21','외부망'),('방화벽\n10.20.30.1:8006','DNAT'),('IPS\n10.20.70.1','업무망 경로'),('xoc-windows01\n10.20.70.10:8006','noVNC')]
    for i,(a,b) in enumerate(row):
        x=20+i*372;f.box((x,120,x+320,330),a+'\n'+b,i%3,34)
        if i<3:f.arrow((x+324,225),(x+368,225))
    f.label((20,440,1480,520),'로그: Windows의 Wazuh 에이전트가 IPS를 거쳐 Manager의 1514번으로 보낸다',36)
    row=[('xoc-windows01\n10.20.70.10','업무망'),('IPS\n10.20.70.1','기본 경로'),('Wazuh Manager\n10.20.32.100:1514','DMZ')]
    for i,(a,b) in enumerate(row):
        x=20+i*500;f.box((x,540,x+440,750),a+'\n'+b,i%3,34)
        if i<2:f.arrow((x+444,645),(x+496,645))
    f.label((20,780,1480,880),'업무망 10.20.70.0/24 · DMZ 10.20.32.0/24 · 외부망 10.20.30.0/24',36)
    f.save(1,'networks')

    # 1-4 opening the Windows screen
    f=Figure(760)
    row=[('Core 로그인','/core/'),('Windows 화면 열기','데이터센터 4층'),('일회용 티켓','30초 · 1회')]
    for i,(a,b) in enumerate(row):
        x=20+i*500;f.box((x,40,x+440,250),a+'\n'+b,i%3,38)
        if i<2:f.arrow((x+444,145),(x+496,145))
    f.arrow((1240,255),(1240,330))
    row=[('Windows 화면','noVNC'),('터미널 서비스','쿠키 확인 후 중계'),('/terminal/windows/open','쿠키 발급 · 8시간')]
    for i,(a,b) in enumerate(row):
        x=20+i*500;f.box((x,340,x+440,550),a+'\n'+b,2-i%3 if i else 1,34)
        if i<2:f.arrow((x+496,445),(x+444,445))
    f.label((20,590,1480,740),'Windows 화면에는 따로 로그인이 없다.\nCore 로그인과 티켓, 쿠키가 접근을 막는다.',36)
    f.save(1,'screen-path')

    # 1-5 from an event to an alert
    f=Figure(1120)
    f.box((40,40,700,230),'Windows 이벤트 로그\n채널 · 공급자 · 이벤트 ID',0,38)
    f.box((800,40,1460,230),'Wazuh 에이전트\nlocalfile · eventchannel',0,38)
    f.arrow((705,135),(795,135))
    f.box((420,330,1080,520),'Wazuh Manager · 1514/TCP\n디코더 · 규칙',1,38)
    f.arrow((1130,235),(900,325))
    f.box((40,640,700,860),'archives.json\n받은 기록 전체\nsiem 컨테이너 안의 파일',2,36)
    f.box((800,640,1460,860),'alerts.json\n규칙과 일치한 기록\n수준 1 이상',2,36)
    f.arrow((600,525),(370,635));f.arrow((900,525),(1130,635))
    f.box((800,940,1460,1090),'Core 수집기 → wazuh-alerts-4.x-*\nDiscover에서 검색',1,34)
    f.arrow((1130,865),(1130,935))
    f.label((40,940,700,1090),'Discover에는\n경보만 있다.',38)
    f.save(1,'event-path')

    # 1-6 where to look when a search returns nothing
    f=Figure(1080)
    rows=[('① Windows','이벤트가 채널에 있는가','Get-WinEvent'),('② 에이전트','그 채널을 읽는가','ossec.conf\nossec.log'),
          ('③ Manager','받았는가','agent_control\narchives.json'),('④ 경보·검색','경보가 되었는가\n기간이 맞는가','Discover')]
    for i,(a,b,c) in enumerate(rows):
        y=30+i*260;f.box((40,y,380,y+200),a,i%3,40);f.box((420,y,960,y+200),b,3,34);f.box((1000,y,1460,y+200),c,3,32)
        if i<3:f.arrow((210,y+204),(210,y+256))
    f.save(1,'no-result')

def chapter02():
    # 2-1 learning order
    f=Figure(560)
    steps=[('2.1~2.3','경로 · 계정\n터널'),('2.4~2.5','암호 오류\n없는 계정'),('2.6','계정 잠금\n4740'),('2.7~2.8','원격 로그온\n기록 잇기')]
    for i,(a,b) in enumerate(steps):
        x=20+i*372;f.box((x,50,x+320,340),a+'\n\n'+b,i%3,40)
        if i<3:f.arrow((x+324,195),(x+368,195))
    f.label((20,380,1480,530),'2.9에서 잠금 정책과 실습 파일을 원상복구한다.',40);f.save(2,'roadmap')

    # 2-2 the tunnel path
    f=Figure(1020)
    f.label((20,20,1480,100),'외부망 10.20.30.0/24',36,align='left')
    f.box((20,110,460,360),'공격 단말\n10.20.30.202\nHydra · xfreerdp3\n127.0.0.1:13389',0,34)
    f.box((540,110,980,360),'방화벽\n10.20.30.1:2222\nDNAT → 10.20.70.21:22',1,34)
    f.arrow((464,235),(536,235));f.label((20,380,740,480),'SSH 터널\nIPS 검사를 거친다',32)
    f.label((20,500,1480,580),'업무망 10.20.70.0/24',36,align='left')
    f.box((540,590,980,840),'office-pc01\n10.20.70.21:22\nsshd · 터널 출구',2,34)
    f.box((1060,590,1480,840),'OFFICE-WIN01\n10.20.70.10:3389\nRDP',0,34)
    f.arrow((760,364),(760,586));f.arrow((984,715),(1056,715))
    f.label((20,860,1480,1000),'Windows는 터널 출구 office-pc01에서 온 연결로 기록한다.\n방화벽에는 외부망에서 3389로 가는 규칙이 없다.',34)
    f.save(2,'tunnel')

    # 2-3 what each record shows
    f=Figure(900)
    rows=[('기록','출발지로 남는 값','공격 단말을 가리키는 값'),
          ('office-pc01\nauth.log · 5715','10.20.30.202\n(공격 단말)','data.srcip'),
          ('Windows 4625\n(유형 3)','IpAddress\n10.20.70.21','WorkstationName\nattacker'),
          ('Windows 4740','—','Caller Computer Name\nattacker'),
          ('Windows 4624\n(유형 10)','IpAddress\n10.20.70.21','없음\n(이름은 OFFICE-WIN01)')]
    for i,(a,b,c) in enumerate(rows):
        y=20+i*172;col=3 if i==0 else i%3
        f.box((20,y,460,y+152),a,col,32);f.box((480,y,940,y+152),b,3,32);f.box((960,y,1480,y+152),c,3,30)
    f.save(2,'sources')

def chapter03():
    # 3-1 learning order
    f=Figure(560)
    steps=[('3.1~3.3','명시적 자격 증명\n4648 · 유형 3'),('3.4~3.5','유형 9\n경보 수준'),('3.6','계정 · 그룹\n4720 · 4732'),('3.7','감사 정책\n4719')]
    for i,(a,b) in enumerate(steps):
        x=20+i*372;f.box((x,50,x+320,340),a+'\n\n'+b,i%3,36)
        if i<3:f.arrow((x+324,195),(x+368,195))
    f.label((20,380,1480,530),'3.8에서 실습 계정과 연결을 원상복구한다.',40);f.save(3,'roadmap')

    # 3-2 one credential use, three records
    f=Figure(980)
    f.box((20,40,520,300),'Docker 세션\nLogonId 0x3A5CF\n관리자 PowerShell',0,34)
    f.box((980,40,1480,300),'victim 자격 증명\nGet-Credential',1,34)
    f.box((440,400,1060,620),'4648\n명시적 자격 증명 사용\nSubject Docker → victim',2,32)
    f.arrow((270,304),(540,396));f.arrow((1230,304),(960,396))
    f.box((20,720,700,940),'4624 유형 3 · NTLM\nvictim 네트워크 로그온',0,32)
    f.box((800,720,1480,940),'C$ 접근 거부\n인증 성공과 권한은 별개',3,32)
    f.arrow((640,624),(400,716));f.arrow((860,624),(1100,716))
    f.save(3,'explicit')

    # 3-3 linking account and group records by SID
    f=Figure(900)
    rows=[('이벤트','이 계정을 가리키는 필드','값'),
          ('4720 계정 생성','TargetSid','…-1002'),
          ('4738 계정 변경','TargetSid','…-1002'),
          ('4732 그룹 추가','MemberSid\n그룹은 TargetSid S-1-5-32-544','…-1002'),
          ('4733 그룹 제거','MemberSid','…-1002'),
          ('4726 계정 삭제','TargetSid','…-1002')]
    for i,(a,b,c) in enumerate(rows):
        y=20+i*142;col=3 if i==0 else i%3
        f.box((20,y,440,y+124),a,col,32);f.box((460,y,1140,y+124),b,3,28 if i==3 else 32);f.box((1160,y,1480,y+124),c,3,32)
    f.save(3,'sid-chain')

def chapter04():
    # 4-1 learning order
    f=Figure(560)
    steps=[('4.1','기준값 · 감사\n4697 · 4698'),('4.2','서비스\n7045 · 4697'),('4.3','예약 작업\n4698 · Sysmon 1'),('4.4','Run 값\nSysmon 13')]
    for i,(a,b) in enumerate(steps):
        x=20+i*372;f.box((x,50,x+320,340),a+'\n\n'+b,i%3,36)
        if i<3:f.arrow((x+324,195),(x+368,195))
    f.label((20,380,1480,530),'4.5에서 현재 상태를 조회하고 4.6에서 원상복구한다.',40);f.save(4,'roadmap')

    # 4-2 registration, execution, current state
    f=Figure(1040)
    heads=['','등록 기록','실행 기록','현재 상태']
    rows=[('서비스','7045 · 4697\nSysmon 13 ImagePath','없음\nSTOPPED · 1077','Win32_Service'),
          ('예약 작업','4698\n작업 XML','Sysmon 1\n부모 Schedule','Get-ScheduledTask'),
          ('Run 값','Sysmon 13\nSetValue','다음 로그온 때\n(이번에는 없음)','Get-ItemProperty')]
    for j,hd in enumerate(heads):
        if hd:f.box((20+j*370,20,20+j*370+350,140),hd,3,34)
    for i,(a,b,c,d) in enumerate(rows):
        y=170+i*285
        f.box((20,y,370,y+255),a,i%3,36)
        for j,t in enumerate((b,c,d)):f.box((390+j*370,y,390+j*370+350,y+255),t,3,28)
    f.save(4,'layers')

    # 4-3 who wrote, where, what
    f=Figure(880)
    f.box((20,40,470,300),'값을 쓴 프로세스\nImage\nreg.exe · Docker',0,32)
    f.box((525,40,975,300),'바뀐 위치\nTargetObject\nHKU\\<SID>\\…\\Run',1,32)
    f.box((1030,40,1480,300),'저장된 명령\nDetails\n…_missing.exe',2,32)
    f.arrow((474,170),(521,170));f.arrow((979,170),(1026,170))
    f.box((20,420,1480,600),'Sysmon 13 한 건 = 누가(Image) 어디에(TargetObject) 무엇을(Details) 썼다',3,32)
    f.box((20,660,1480,840),'Details의 프로그램이 실행되었다는 뜻이 아니다 · 실행은 Sysmon 1로 확인',3,32)
    f.save(4,'registry')

def chapter05():
    # 5-1 learning order
    f=Figure(560)
    steps=[('5.2','인코딩 명령\nSysmon 1 · 4104'),('5.3','다운로드 실행\nSysmon 3 · 웹 로그'),('5.4','스크립트 블록\n4104 · ProcessId'),('5.5 · 5.6','certutil\nWINWORD · cmd')]
    for i,(a,b) in enumerate(steps):
        x=20+i*372;f.box((x,50,x+320,340),a+'\n\n'+b,i%3,34)
        if i<3:f.arrow((x+324,195),(x+368,195))
    f.label((20,380,1480,530),'5.1에서 기준값을 보고, 5.7에서 한 번에 찾고, 5.8에서 원상복구한다.',40);f.save(5,'roadmap')

    # 5-2 what each record shows
    f=Figure(1040)
    heads=['','Sysmon 1\nCommandLine','4104\nScriptBlockText','Wazuh 경보']
    rows=[('-EncodedCommand','Base64 문자열\nVwByAGkA…','복원된 명령\nWrite-Output …','92057 · 12\n91809 · 10'),
          ('IEX 다운로드','명령 줄 그대로\nDownloadString(…)','같은 문장','91837 · 4\n웹 31101 · 5'),
          ('-Command { }','PowerShell이 만든\n-encodedCommand','원래 블록\n수준 Warning','92057 · 12\n4104 경보 없음')]
    for j,hd in enumerate(heads):
        if hd:f.box((20+j*370,20,20+j*370+350,140),hd,3,30)
    for i,(a,b,c,d) in enumerate(rows):
        y=170+i*285
        f.box((20,y,370,y+255),a,i%3,32)
        for j,t in enumerate((b,c,d)):f.box((390+j*370,y,390+j*370+350,y+255),t,3,28)
    f.save(5,'layers')

    # 5-3 address on each side of NAT
    f=Figure(620)
    f.box((20,60,470,330),'Windows 안\nSysmon 3 SourceIp\n172.30.70.2',0,32)
    f.box((525,60,975,330),'실습망\nIPS 허용 규칙\n:8080만',1,32)
    f.box((1030,60,1480,330),'web 서버\nApache 접근 로그\n10.20.70.10',2,32)
    f.arrow((474,195),(521,195));f.arrow((979,195),(1026,195))
    f.box((20,420,1480,580),'같은 연결이 양쪽에서 다른 주소로 보인다 · 시각과 포트 8080으로 잇는다',3,32)
    f.save(5,'nat')

    # 5-4 process tree with GUIDs
    f=Figure(900)
    f.box((20,40,1480,220),'powershell.exe  ProcessId 8688\n{1b387ab5-5622-6b15-2901-…}',3,32)
    f.arrow((750,224),(750,276))
    f.box((20,280,1480,460),'WINWORD.EXE  ProcessId 7312  (Sysmon 1 23437)\nC:\\Windows\\Temp\\book2_ch05 · Company -',1,32)
    f.arrow((750,464),(750,516))
    f.box((20,520,1480,700),'cmd.exe  ProcessId 4916  (Sysmon 1 23439)\nParentProcessGuid {…-9a03-…} = WINWORD',2,32)
    f.label((20,730,1480,880),'이름이 아니라 경로 · 서명 · 부모를 본다. 프로세스 번호는 재사용되므로 GUID로 잇는다.',36)
    f.save(5,'tree')

def chapter06():
    # 6-1 learning order
    f=Figure(560)
    steps=[('6.2','LSASS 보호\nRunAsPPL'),('6.3','LSASS 접근\nSysmon 10'),('6.4','반복 HTTP\nSysmon 3 · 웹'),('6.5','DNS 질의\nSysmon 22')]
    for i,(a,b) in enumerate(steps):
        x=20+i*372;f.box((x,50,x+320,340),a+'\n\n'+b,i%3,34)
        if i<3:f.arrow((x+324,195),(x+368,195))
    f.label((20,380,1480,530),'6.1에서 센서 설정을 보고, 6.6에서 하나의 GUID로 잇고, 6.7에서 확인한다.',40);f.save(6,'roadmap')

    # 6-2 access rights against protected lsass
    f=Figure(900)
    heads=['요청 권한','결과','Sysmon 10']
    for j,hd in enumerate(heads):f.box((20+j*495,20,20+j*495+475,140),hd,3,30)
    rows=[('0x1000\n제한된 정보 조회','허용\nStartTime 읽기','남음\n24189'),
          ('0x1410\n정보 · 메모리 읽기','거부\n오류 5','없음'),
          ('0x1fffff\n모든 권한','거부\n오류 5','없음')]
    for i,(a,b,c) in enumerate(rows):
        y=170+i*230
        for j,t in enumerate((a,b,c)):f.box((20+j*495,y,20+j*495+475,y+205),t,i if j==0 else 3,30)
    f.save(6,'access')

    # 6-3 same source port on both sides
    f=Figure(620)
    f.box((20,60,470,330),'Windows 안\nSysmon 3\n172.30.70.2:50650',0,32)
    f.box((525,60,975,330),'실습망\n주소만 바뀜\n포트 유지',1,32)
    f.box((1030,60,1480,330),'web 서버\nModSecurity\n10.20.70.10:50650',2,32)
    f.arrow((474,195),(521,195));f.arrow((979,195),(1026,195))
    f.box((20,420,1480,580),'주소는 달라도 출발 포트가 같다 · 시각은 2초 어긋났다',3,32)
    f.save(6,'port')

    # 6-4 one process GUID ties the records
    f=Figure(760)
    f.box((20,40,1480,200),'관리자 PowerShell  ProcessId 8688\nProcessGuid {1b387ab5-5622-6b15-2901-…}',3,32)
    items=[('4104\nGet-Process\n→ 91815'),('Sysmon 10\nlsass 0x1000\n경보 없음'),('Sysmon 3\n8080 세 번\n경보 없음'),('Sysmon 22\n이름 질의\n경보 없음')]
    for i,t in enumerate(items):
        x=20+i*372;f.arrow((x+160,204),(x+160,276));f.box((x,280,x+340,560),t,i%3,30)
    f.label((20,590,1480,740),'Windows 경보는 91815 하나였다. 4104는 ProcessId로, Sysmon은 GUID로 잇는다.',36)
    f.save(6,'guid')

def chapter07():
    # 7-1 learning order
    f=Figure(560)
    steps=[('7.2','원본 보존\nEVTX · 해시'),('7.3','로그 삭제\n1102 · 104'),('7.4','탐지와 조치\n1116 · 1117'),('7.5','설정 변경\n5007')]
    for i,(a,b) in enumerate(steps):
        x=20+i*372;f.box((x,50,x+320,340),a+'\n\n'+b,i%3,34)
        if i<3:f.arrow((x+324,195),(x+368,195))
    f.label((20,380,1480,530),'7.1에서 로그 크기와 수집 채널을 보고, 7.6에서 경보를 모으고, 7.7에서 확인한다.',40);f.save(7,'roadmap')

    # 7-2 where the Security records remain after clearing
    f=Figure(640)
    f.box((20,40,470,330),'Windows 원본\nSecurity 로그\n3776건 → 1건',0,32)
    f.box((525,40,975,330),'보존 사본\nSecurity.evtx\n3776건 · 해시 같음',1,32)
    f.box((1030,40,1480,330),'Core archives\nManager가 받은 기록\n3776번 포함',2,32)
    f.box((20,400,1480,580),'지운 것은 원본 하나다 · 사본과 Core의 기록은 남는다',3,32)
    f.save(7,'remain')

    # 7-3 who cleared the log
    f=Figure(700)
    f.box((20,40,470,320),'Sysmon 1 25138\nwevtutil cl Security\nPID 4476 · 부모 8688',0,30)
    f.box((525,40,975,320),'Security 1102\n기록 3777\nClientProcessId 4476',1,30)
    f.box((1030,40,1480,320),'Wazuh 63103\n수준 5\nThe audit log was cleared',2,30)
    f.arrow((474,180),(521,180));f.arrow((979,180),(1026,180))
    f.box((20,390,1480,560),'Application 삭제 → System 104(기록 634) → 63104',3,32)
    f.label((20,580,1480,690),'1102의 ClientProcessId와 Sysmon 1의 ProcessId가 같다.',36)
    f.save(7,'clear')

    # 7-4 detection then action
    f=Figure(700)
    steps=[('03:23:18','EICAR 파일\n쓰기'),('03:23:19','1116 탐지\nNot Applicable'),('03:23:27','파일\n아직 있음'),('03:23:40','1117 조치\nQuarantine')]
    for i,(a,b) in enumerate(steps):
        x=20+i*372;f.box((x,40,x+320,320),a+'\n\n'+b,i%3,30)
        if i<3:f.arrow((x+324,180),(x+368,180))
    f.box((20,390,1480,560),'Wazuh 62123 수준 12(탐지) · 62124 수준 3(조치)',3,32)
    f.label((20,580,1480,690),'탐지와 격리 사이에 21초가 있었다. 조치 결과는 1117로 본다.',36)
    f.save(7,'defender')

def chapter08():
    # 8-1 learning order
    f=Figure(560)
    steps=[('8.1','기준값\nOS · 업데이트'),('8.2','SCA 결과\n통과 · 실패'),('8.3','실패 항목과\n앞 장의 기록'),('8.4','고치고\n다시 점검')]
    for i,(a,b) in enumerate(steps):
        x=20+i*372;f.box((x,50,x+320,340),a+'\n\n'+b,i%3,34)
        if i<3:f.arrow((x+324,195),(x+368,195))
    f.label((20,380,1480,530),'8.5에서 우선순위를 정하고, 8.6에서 되돌리고, 8.7에서 경보를 모은다.',40);f.save(8,'roadmap')

    # 8-2 fix and verify
    f=Figure(700)
    steps=[('auditpol\n레지스트리','설정 변경'),('Security 4719\n→ 60112','정책 변경 기록'),('whoami\n→ 4688 3811','새 기록 확인'),('SCA 재점검\n→ 19010','failed → passed')]
    for i,(a,b) in enumerate(steps):
        x=20+i*372;f.box((x,40,x+320,320),a+'\n\n'+b,i%3,30)
        if i<3:f.arrow((x+324,180),(x+368,180))
    f.box((20,390,1480,560),'되돌리면 4719 Success removed → 60112, SCA 19011 passed → failed',3,30)
    f.label((20,580,1480,690),'고친 것은 기록과 재점검 결과, 두 가지로 확인한다.',36)
    f.save(8,'fix')

def chapter09():
    # 9-1 learning order
    f=Figure(560)
    steps=[('9.1','기준값\nrootcheck · FIM'),('9.2','시험 파일\n두 개'),('9.3','Wazuh 경보\n513 · 554'),('9.4','파일 판정\n해시 · 서명 · 검사')]
    for i,(a,b) in enumerate(steps):
        x=20+i*372;f.box((x,50,x+320,340),a+'\n\n'+b,i%3,34)
        if i<3:f.arrow((x+324,195),(x+368,195))
    f.label((20,380,1480,530),'9.5에서 외부 판정의 범위를 보고, 9.6에서 되돌리고 경보를 모은다.',40);f.save(9,'roadmap')

    # 9-2 what each alert is based on
    f=Figure(700)
    f.box((20,40,730,330),'rootcheck 513 · 수준 9\n파일 이름 · 경로가 목록과 같다\n해시 없음',0,30)
    f.box((770,40,1480,330),'FIM 554 · 수준 5\n감시 폴더에 파일이 생겼다\nSHA-256 · MD5 · 크기',1,30)
    f.box((20,390,1480,560),'판정 근거: 크기 · SHA-256 · 서명 · Defender 검사 · 만든 프로세스(Sysmon 11)',3,30)
    f.label((20,580,1480,690),'경보는 조사를 시작하는 신호다. 판정은 근거를 모아 내린다.',36)
    f.save(9,'basis')

K10_GAP='약 28분'

def chapter10():
    # 10-1 learning order
    f=Figure(560)
    steps=[('10.1','기준값\n연결 · 대응 설정'),('10.2','정상 중지\n506 · 503'),('10.3','비정상 종료\n504'),('10.4','자동 대응\n5712 → 차단')]
    for i,(a,b) in enumerate(steps):
        x=20+i*372;f.box((x,50,x+320,340),a+'\n\n'+b,i%3,34)
        if i<3:f.arrow((x+324,195),(x+368,195))
    f.label((20,380,1480,530),'10.5에서 자동 대응의 위험을 보고, 10.6에서 되돌리고 경보를 모은다.',40);f.save(10,'roadmap')

    # 10-2 stop and kill
    f=Figure(700)
    f.box((20,40,730,330),'Stop-Service · 정상 중지\n에이전트가 "멈춘다"를 알린다\n506 바로 · Disconnected 바로',0,30)
    f.box((770,40,1480,330),'Stop-Process · 비정상 종료\n아무것도 알리지 못한다\n'+K10_GAP+' 뒤 504 · 그동안 Active',1,30)
    f.box((20,390,1480,560),'멈춘 동안 생긴 기록(4719 4046)은 다시 시작해도 수집되지 않는다',3,30)
    f.label((20,580,1480,690),'경보가 없다는 것과 수집이 끊겼다는 것을 구분한다.',36)
    f.save(10,'outage')

    # 10-3 active response flow
    f=Figure(700)
    steps=[('5710 × 8\n2분 안','없는 계정 실패'),('5712 · 수준 10','무차별 대입'),('wazuh-execd\nfirewall-drop','office-pc01에서 실행'),('iptables DROP\n180초','10.20.30.202')]
    for i,(a,b) in enumerate(steps):
        x=20+i*372;f.box((x,40,x+320,320),a+'\n\n'+b,i%3,30)
        if i<3:f.arrow((x+324,180),(x+368,180))
    f.box((20,390,1480,560),'180초 뒤 delete · 규칙이 지워진다 · 651 · 652 경보는 없다(로그를 수집하지 않음)',3,30)
    f.label((20,580,1480,690),'차단은 경보가 아니라 대상 PC의 iptables와 실행 기록으로 확인한다.',36)
    f.save(10,'ar')

def chapter11():
    # 11-1 learning order
    f=Figure(560)
    steps=[('11.1','센서 위치\nfw · IPS · WAF'),('11.2','요청 세 개\n200 · 000 · 403'),('11.3','한 주소 찾기\n네 필드 · 26건'),('11.4~11.5','ATT&CK 태그\n일일 고위험')]
    for i,(a,b) in enumerate(steps):
        x=20+i*372;f.box((x,50,x+320,340),a+'\n\n'+b,i%3,34)
        if i<3:f.arrow((x+324,195),(x+368,195))
    f.label((20,380,1480,530),'11.6에서 이 장의 경보를 모으고 점검표를 채운다.',40);f.save(11,'roadmap')

    # 11-2 sensor path
    f=Figure(700)
    steps=[('공격 단말\n10.20.30.202','curl'),('fw\nnftables','110001'),('ips\nSuricata -q 0','110020 · 86601'),('web\nWAF · Apache','119672 · 110007')]
    for i,(a,b) in enumerate(steps):
        x=20+i*372;f.box((x,40,x+320,320),a+'\n\n'+b,i%3,30)
        if i<3:f.arrow((x+324,180),(x+368,180))
    f.box((20,390,1480,560),'모든 기록 → Wazuh(xoc-c1 이벤트 110000번대 + 원본 로그의 기본 규칙)',3,30)
    f.label((20,580,1480,690),'요청 하나가 장비마다 따로 기록된다. 출발지 필드 이름도 다르다.',36)
    f.save(11,'sensors')

    # 11-3 where each request stopped
    f=Figure(700)
    f.box((20,40,480,330),'요청 1 · 정상\n\nfw → IPS → WAF 경고\n→ Apache 200',0,30)
    f.box((520,40,980,330),'요청 2 · IPS 표식\n\nfw → IPS drop\nweb 기록 없음 · 000',1,30)
    f.box((1020,40,1480,330),'요청 3 · SQL 삽입\n\nfw → IPS 통과\n→ WAF 차단 · 403',2,30)
    f.box((20,390,1480,560),'한쪽 기록이 비어 있다고 일이 없었던 것은 아니다',3,30)
    f.label((20,580,1480,690),'막힌 곳 뒤의 장비에는 기록이 없다.',36)
    f.save(11,'trace')

    # 11-4 daily review funnel
    f=Figure(700)
    steps=[('수준 10 이상\n474건','하루'),('rule.id로 묶기\n80710 = 420','한 규칙이 90%'),('규칙 · 시각\n다섯 분류','환경 · 계획 · 실습'),('담당 · 기한\n다음 조치','일일 관제 기록')]
    for i,(a,b) in enumerate(steps):
        x=20+i*372;f.box((x,40,x+320,320),a+'\n\n'+b,i%3,30)
        if i<3:f.arrow((x+324,180),(x+368,180))
    f.box((20,390,1480,560),'수준 7의 차단 경보(110020 · 119672)는 출발지별로 따로 센다',3,30)
    f.label((20,580,1480,690),'규칙을 끄기 전에 왜 났는지부터 확인한다.',36)
    f.save(11,'daily')

def chapter12():
    # 12-1 learning order
    f=Figure(560)
    steps=[('12.1','기간과 모집단\n2,684,294건'),('12.2','한 주소 찾기\n네 필드 · 152건'),('12.3','주소 없는 기록\n계정 · 이름 피벗'),('12.4~12.5','Dev Tools 집계\n규칙 · 시간')]
    for i,(a,b) in enumerate(steps):
        x=20+i*372;f.box((x,50,x+320,340),a+'\n\n'+b,i%3,34)
        if i<3:f.arrow((x+324,195),(x+368,195))
    f.label((20,380,1480,530),'12.6에서 한 주소의 기록을 표 한 장으로 정리한다.',40);f.save(12,'roadmap')

    # 12-2 pivot chain
    f=Figure(700)
    steps=[('공격 단말\n10.20.30.202','IP 네 필드\n152건'),('office-pc01\nstudent 로그인','5715 · 17:14'),('터널 출구\n10.20.70.21','Windows 주소\n14건'),('Workstation\nattacker','4625 · 4624\n13건')]
    for i,(a,b) in enumerate(steps):
        x=20+i*372;f.box((x,40,x+320,320),a+'\n\n'+b,i%3,30)
        if i<3:f.arrow((x+324,180),(x+368,180))
    f.box((20,390,1480,560),'주소가 바뀌는 곳에서는 계정 · 시각 · 이름으로 다음 기록을 찾는다',3,30)
    f.label((20,580,1480,690),'IP 하나로 찾은 152건에는 Windows 기록이 없다.',36)
    f.save(12,'pivot')

    # 12-3 filter and aggregation
    f=Figure(700)
    f.box((20,40,720,330),'필터\n\n조건에 맞는 문서를 고른다\nDiscover 검색 · _count',0,30)
    f.box((780,40,1480,330),'집계\n\n고른 문서를 묶어 센다\nterms · cardinality · date_histogram',1,30)
    f.box((20,390,1480,560),'terms는 상위 size개만 돌려준다. 나머지는 sum_other_doc_count에 있다',3,30)
    f.label((20,580,1480,690),'집계 결과 옆에 기간 · 분모 · 누락 건수를 함께 적는다.',36)
    f.save(12,'aggs')

def chapter13():
    # 13-1 learning order
    f=Figure(560)
    steps=[('13.1','세션 연결\n근거 등급'),('13.2~13.3','IP 점수\n수준 높은 규칙'),('13.4','시간 지표\n수준 제곱 합'),('13.5','라벨로 평가\n정밀도 · 재현율')]
    for i,(a,b) in enumerate(steps):
        x=20+i*372;f.box((x,50,x+320,340),a+'\n\n'+b,i%3,34)
        if i<3:f.arrow((x+324,195),(x+368,195))
    f.label((20,380,1480,530),'점수는 조사 순서를 정하는 도구이다. 판정은 원문으로 한다.',40);f.save(13,'roadmap')

    # 13-2 evidence grades
    f=Figure(700)
    g=[('직접','원문에 출발지 ·\n계정이 있다\n5715 10.20.30.202'),('연결','세션 근거로 잇는다\nattacker ·\n10.20.70.21'),('후보','시각 · 호스트만\n맞는다\n5715 10.20.30.21'),('미귀속','이을 근거가 없다\n4738 · net accounts')]
    for i,(a,b) in enumerate(g):
        x=20+i*372;f.box((x,40,x+320,330),a+'\n\n'+b,i%3,30)
    f.box((20,390,1480,560),'시간상 가까움은 후보까지다. 세션 · 계정 · 이름이 이어져야 연결이다',3,30)
    f.label((20,580,1480,690),'미귀속 기록은 지우지 않고 근거와 함께 남긴다.',36)
    f.save(13,'grades')

    # 13-3 score model
    f=Figure(700)
    f.box((20,40,720,330),'단계 점수\n\n가장 깊은 확인 단계 하나\n공격 시도 10 · 인증 시도 14 · 접근 30',0,30)
    f.box((780,40,1480,330),'부가 점수\n\n최대 수준 · 규칙 종류\n차단 50건 이상 · 업무 외 비율',1,30)
    f.box((20,390,1480,560),'합계(상한 100)로 조사 순서를 정한다. 미확인 입력은 0이 아니라 미확인이다',3,30)
    f.label((20,580,1480,690),'기준값을 정답을 본 뒤 고르면 평가가 부풀려진다.',36)
    f.save(13,'score')

def appendix():
    out=ROOT/'assets/figures/rev02/appendix';out.mkdir(parents=True,exist_ok=True)
    # A-1 where a missing record stops
    f=Figure(760)
    st=[('원본','Windows 채널\nauth.log · eve.json'),('에이전트','WazuhSvc\nlocalfile · 연결'),('Manager','siem 컨테이너\n디코더 · 규칙'),('인덱서','wazuh-alerts-*\n적재 · 자료형'),('화면','Discover\n기간 · 필터')]
    for i,(a,b) in enumerate(st):
        x=10+i*298;f.box((x,40,x+262,330),a+'\n\n'+b,i%3,26)
        if i<4:f.arrow((x+264,185),(x+296,185))
    f.box((20,390,1480,560),'앞에서부터 확인한다. 기록이 처음 사라진 곳이 원인이다',3,32)
    f.label((20,580,1480,740),'예: 10장 4046은 원본에 있고 archives에 없다 → 에이전트 중지 구간.\n6장 Sysmon 22는 원본에 없다 → 같은 창의 DNS 캐시.',32)
    f.im.save(out/'check-path.png')

if __name__=='__main__':
    chapter01();print('chapter 1 diagrams written')
    chapter02();print('chapter 2 diagrams written')
    chapter03();print('chapter 3 diagrams written')
    chapter04();print('chapter 4 diagrams written')
    chapter05();print('chapter 5 diagrams written')
    chapter06();print('chapter 6 diagrams written')
    chapter07();print('chapter 7 diagrams written')
    chapter08();print('chapter 8 diagrams written')
    chapter09();print('chapter 9 diagrams written')
    chapter10();print('chapter 10 diagrams written')
    chapter11();print('chapter 11 diagrams written')
    chapter12();print('chapter 12 diagrams written')
    chapter13();print('chapter 13 diagrams written')
    appendix();print('appendix diagrams written')
