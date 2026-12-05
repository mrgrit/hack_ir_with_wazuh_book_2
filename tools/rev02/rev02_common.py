"""Small authoring vocabulary; never executes learner commands."""
from pathlib import Path
import json
ROOT=Path(__file__).resolve().parents[2]
CORE_COMMIT='6625b747ac1f00009c9f9998f103c8080a9906d8'
def p(text):return {'type':'p','text':text}
def h(text):return {'type':'h','text':text}
def ul(*items):return {'type':'list','items':list(items),'keep':False}
def ol(*items):return {'type':'list','style':'number','items':list(items),'keep':False}
def table(head,rows,widths):return {'type':'table','head':head,'rows':rows,'widths':widths}
def box(kind,*texts):return {'type':'box','kind':kind,'text':list(texts)}
def code(text):return {'type':'code','text':text}
def image(path,caption,width=127,**kw):return {'type':'image','path':path,'caption':caption,'width_mm':width,**kw}
def link(name,url):return {'type':'link','text':name,'url':url}
class Chapter:
    def __init__(self,number,title):
        self.number=number;self.title=title;self.pages=[];self.inputs=[];self.counts={}
    def section(self,title,*blocks,brk=False,level='section',kind='body'):
        self.pages.append({'title':title,'kind':kind,'level':level,'break':brk,'blocks':list(blocks)})
    def command(self,text,purpose,syntax,result,where='Core VM · ccc 터미널',prefix='C'):
        self.counts[prefix]=self.counts.get(prefix,0)+1
        item={'type':'command','id':f'{prefix}{self.number:02}-{self.counts[prefix]:02}', 'where':where,'text':text,'purpose':purpose,'syntax':syntax,'result':result}
        self.inputs.append(item);return item
    def save(self):
        out=ROOT/'manuscript/REV02';out.mkdir(parents=True,exist_ok=True)
        ex=ROOT/f'examples/rev02/chapter{self.number:02}';ex.mkdir(parents=True,exist_ok=True)
        data={'title':self.title,'series':'해킹·침해대응 실무 with Wazuh · 2권','revision':'REV02','baseline':CORE_COMMIT,'pages':self.pages}
        (out/f'volume02-chapter{self.number:02}.json').write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n','utf8')
        for item in self.inputs:(ex/(item['id']+'.txt')).write_text(item['text']+'\n','utf8')
        # Keep hand-written sections (from the first '## ' heading) when regenerating the list.
        readme=ex/'README.md';extra=''
        if readme.exists():
            old=readme.read_text('utf8');at=old.find('\n## ')
            if at>=0:extra='\n'+old[at:].strip('\n')+'\n'
        readme.write_text('# '+self.title+' 복사용 입력\n\n입력 위치와 선행 조건은 같은 번호의 본문을 따른다. 여러 명령을 일괄 실행하지 않는다.\n\n'+'\n'.join(f"- `{b['id']}.txt` — {b['where']} — {b['purpose']}" for b in self.inputs)+'\n'+extra,'utf8')
        print(f'Chapter {self.number}: {len(self.pages)} sections, {len(self.inputs)} input blocks')
