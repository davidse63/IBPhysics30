from pathlib import Path
import fitz,json,zipfile
from docx import Document
from lxml import etree
out=Path('working/text');out.mkdir(parents=True,exist_ok=True)
rows=[]
for p in Path('sources').rglob('*'):
 if not p.is_file():continue
 text=''; pages=0
 try:
  if p.suffix=='.pdf':
   d=fitz.open(p);pages=len(d);text='\n'.join(f'\n=== PDF PAGE {i+1} ===\n'+page.get_text() for i,page in enumerate(d));d.close()
  elif p.suffix=='.docx':
   d=Document(p);text='\n'.join(x.text for x in d.paragraphs)+'\n'+'\n'.join(' | '.join(c.text for c in r.cells) for t in d.tables for r in t.rows)
  elif p.suffix in ['.ppsx','.pptx']:
   with zipfile.ZipFile(p) as z:
    names=sorted([n for n in z.namelist() if __import__('re').match(r'ppt/slides/slide\d+.xml$',n)],key=lambda n:int(__import__('re').search(r'(\d+).xml',n).group(1)))
    pages=len(names);text='\n'.join(f'\n=== SLIDE {i+1} ===\n'+'\n'.join(etree.fromstring(z.read(n)).xpath('//*[local-name()="t"]/text()')) for i,n in enumerate(names))
  else:continue
  dest=out/(p.parent.name+'__'+p.stem+'.txt');dest.write_text(text,encoding='utf-8')
  rows.append(dict(path=str(p),pages=pages,chars=len(text),text=str(dest)))
 except Exception as e:rows.append(dict(path=str(p),error=str(e)))
Path('working/inventory.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf-8')
for r in rows:print(r['path'],r.get('pages'),r.get('chars'),r.get('error',''))
