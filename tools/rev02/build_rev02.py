"""REV02: book 1 REV05 B5 layout (copied from book 1 tools)."""
from pathlib import Path
from copy import deepcopy
import sys
from build_volume01_rev03 import build,style_input
from docx import Document
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.enum.text import WD_ALIGN_PARAGRAPH
ROOT=Path(__file__).resolve().parents[2]
def finish(path):
    doc=Document(path)
    for number,paragraph in enumerate(doc.paragraphs):
        if any(run.font.name=='Consolas' for run in paragraph.runs) and not any(run.font.name not in (None,'Consolas') for run in paragraph.runs):
            paragraph.alignment=WD_ALIGN_PARAGRAPH.LEFT
        if paragraph.text.startswith(('목적  ','구문  ')):
            paragraph.paragraph_format.keep_together=True
        if paragraph.text=='192.168.16.51 dvwa.xoc.range':
            style_input(paragraph)
            doc.paragraphs[number-1].paragraph_format.keep_with_next=True
    for node in list(doc.element.body.iter(qn('w:r'))):
        texts=node.findall(qn('w:t'))
        if len(texts)!=1 or '\\' not in (texts[0].text or ''):continue
        # Korean book fonts render U+005C as a won sign. Give that character
        # an explicit monospace Latin/East Asian face without touching the text.
        text=texts[0].text;parent=node.getparent();pos=parent.index(node)
        for i,part in enumerate(text.split('\\')):
            if i:
                new=deepcopy(node)
                for child in list(new):
                    if child.tag!=qn('w:rPr'):new.remove(child)
                pr=new.get_or_add_rPr();fonts=pr.get_or_add_rFonts()
                for name in ['ascii','hAnsi','eastAsia','cs']:fonts.set(qn('w:'+name),'Consolas')
                t=OxmlElement('w:t');t.text='\\';new.append(t);parent.insert(pos,new);pos+=1
            if part:
                new=deepcopy(node);new.find(qn('w:t')).text=part
                new.find(qn('w:t')).set(qn('xml:space'),'preserve');parent.insert(pos,new);pos+=1
        parent.remove(node)
    doc.save(path)
if __name__=='__main__':
    paths=[Path(p) for p in sys.argv[1:]]
    if not paths:raise SystemExit('Specify one completed chapter JSON for sequential authoring.')
    for path in paths:
        target=path.resolve()
        if target.parent!=(ROOT/'manuscript/REV02').resolve():raise SystemExit('Only REV02 output is permitted.')
        build(target)
        finish(target.with_suffix('.docx'))
