"""Build Physics only, from the organized v4 tree. Run from any directory."""
from pathlib import Path
import csv, re, shutil
from lxml import html as H, etree
from html import escape as esc
from playwright.sync_api import sync_playwright
from figures5 import figs
import pymupdf as pdf
tools=Path(__file__).resolve().parent
root=tools.parent
out=root/'output'
review=out/'final_review'
assets=out/'_assets'/'v5'
assets.mkdir(exist_ok=True)
pack='Kevin_Physics_Study_Pack_v5.html'
guide='Kevin_Physics_Study_Guide_v5.pdf'
work='Kevin_Physics_Concept_Practice_v5.pdf'
def read(p):return p.read_text(encoding='utf8')
def save(p,s):p.write_text(s,encoding='utf8')
def rows(name):return {k:v for k,*v in (s.split('|') for s in read(tools/(name+'5.txt')).splitlines() if s)}
notes=rows('reading')
tasks=rows('practice')
tests=rows('retest')
labs=['1.3','3.2','4.3','4.5','5.3','6.2','8.2']
if not (review/'index_v4.html').exists():shutil.copyfile(review/'index.html',review/'index_v4.html')
if not (root/'START_HERE_v4.html').exists():shutil.copyfile(root/'START_HERE.html',root/'START_HERE_v4.html')
s=read(out/pack.replace('v5','v4')).replace('edition v4','edition v5').replace('guide v4','guide v5').replace('full v4','full v5').replace('23 explanatory figures','41 explanatory figures across 36 concepts').replace('in the project root','in original_downloads/').replace(guide.replace('v5','v4'),guide).replace('archive/Kevin_Physics_Study_Pack_v3.html',pack.replace('v5','v4'))
a=H.fromstring(s)
node=a.get_element_by_id
frag=H.fragment_fromstring
def serialize(a):return '<!doctype html>\n'+H.tostring(a,encoding='unicode',method='html')
titles={k:node('c'+k).find('h3').text_content().split(' ',1)[1] for k in notes}
def link(k):return f'<a href="#c{k}">{k} {esc(titles[k])}</a>'
index=[]
images={}
for k,(ask,see,why,eq,change,answer,trap) in notes.items():
 card=node('c'+k)
 old=card.xpath('./figure[@class="teaching-figure"]')
 paths=[]
 for i,(title,svg) in enumerate(figs.get(k,[]),1):
  file=assets/f'{k}-{i}.svg'
  save(file,svg)
  paths.append((title,file.relative_to(out).as_posix()))
 if not paths:paths=[(f.find('figcaption').text_content().split('Open larger')[0].replace('Read the picture:','').strip(),f.find('img').get('src')) for f in old]
 for f in old:card.remove(f)
 assert paths,k
 images[k]=paths
 section='<section class="read5"><p><b>Predict first</b> · '+esc(ask)+'</p>'
 for title,src in paths:
  index.append([k,'../'+src,title,see,why,eq,change,answer,trap])
  section+=f'<figure><a href="{src}" target="_blank"><img src="{src}" alt="{esc(title)}"></a><figcaption>{esc(title)} <a class="online" href="{src}" target="_blank">Enlarge ↗</a></figcaption></figure>'
 for label,val in [('Read the diagram',see),('Why it works',why),('Connect the equation',eq)]:
  section+=f'<p><b>{label}</b> · {esc(val)}</p>'
 section+=f'<details><summary>Change one condition · {esc(change)}</summary><p>{esc(answer)}</p></details><p class="trap"><b>Watch for this</b> · {esc(trap)}</p>'
 if k in tasks:section+=f'<a class="online" href="final_review/{work}#page={list(tasks).index(k)+1}">Try worksheet {list(tasks).index(k)+1} ↗</a>'
 if k in labs:section+=f'<div id="lab{k}" class="lab5" data-lab="{k}"></div>'
 card.find('section').addnext(frag(section+'</section>'))
for card in a.xpath('//article[@class="concept"]'):
 k=card.get('id')[1:]
 card.find('h3').addnext(frag(f'<a class="online watch" href="../animations/index.html#{k}" target="_blank" rel="noopener"><span aria-hidden="true">▶  </span>Watch animation {k}</a>'))
assert len(index)==41 and len(notes)==36
with (out/'reference/Illustration_Index_v5.csv').open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.writer(f);w.writerow('Concept,File,Caption,Observe,Explain,Equation,Variation,Answer,Trap'.split(','));w.writerows(index)
loc=node('visual-locator')
loc.replace(loc.find('p'),frag('<p>'+' · '.join(map(link,notes))+'</p>'))
loc.addprevious(frag('<section class="online" id="experiments"><h2>Seven offline experiments</h2><p>Make a prediction. Move one slider at a time and use Reset to repeat the trial.</p><ol>'+''.join(f'<li><a href="#lab{k}">{titles[k]}</a></li>' for k in labs)+'</ol></section>'))
nav=a.find('.//nav')
nav.remove(nav[4]) if nav[4].get('href')=='#v4-start' else None
nav[0].text='Study guide v5'
nav.insert(1,frag('<a href="#experiments">Interactive experiments</a>'))
nav.insert(2,frag(f'<a href="final_review/{work}">20 physics worksheets</a>'))
nav.insert(3,frag('<a href="final_review/index.html">Diagnostic and retest</a>'))
node('v4-start').find('h1').addnext(frag(f'<p class="online"><a href="#experiments">Run an experiment</a> · <a href="final_review/{work}">Physics workbook</a> · <a href="final_review/index.html">Exam review</a> · <a href="reference/Illustration_Index_v5.csv">Figure index</a></p>'))
style=etree.SubElement(a.find('head'),'style')
style.text=read(tools/'style5.css')+'.concept h3:has(+.watch){margin-bottom:10px}.concept a.watch{display:inline-block;padding:9px 16px;border-radius:7px;background:#096761;color:#fff;font:600 16px/1.5 Arial,sans-serif;text-decoration:none}.concept a.watch:hover,.concept a.watch:focus-visible{background:#064c49;text-decoration:underline}@media print{.concept a.watch{display:none}}'
body=etree.SubElement(a,'body')
body.extend([nav,a.find('.//main')])
script=etree.SubElement(body,'script')
script.text=read(tools/'labs5.js')
save(out/pack,serialize(a))
b=H.fromstring(read(review/'index_v4.html').replace('Kevin_Concept_Practice.pdf',work).replace('Study_Pack_v4','Study_Pack_v5').replace('Check the answer page','Check pages 21–25').replace('Try next','Retest').replace('>Retest</a>','>Transfer</a>').replace('4. Before','5. Before'))
sub=b.get_element_by_id
ul=sub('concepts').find('ul')
ul.getparent().replace(ul,frag('<details><summary>Find a worksheet by topic</summary><ol>'+''.join(f'<li><a href="{work}#page={i}">{titles[k]}</a></li>' for i,k in enumerate(tasks,1))+'</ol></details>'))
sec=sub('set-b')
sec.find('h2').text='4. Set B · Transfer practice'
sec.find('p').text='About a week later, try these official questions. Some use a different skill from the same topic. Record transfer separately from the same-skill score. Replace a familiar item with an unseen one.'
b.find('.//nav/a[@href="#set-b"]').addprevious(frag('<a href="#same">Retest</a>'))
part='<section id="same"><h2>3. Same-skill retest</h2><p>Wait 2–3 days. Retry the skills you missed or guessed in Set A. These ten original practice items are separate from the official exam. Give yourself one point only when both the answer and reasoning are correct.</p>'
for tr,(item,(k,question,answer)) in zip(sub('set-a').xpath('.//tr[td[4]]'),tests.items(),strict=True):
 assert tr[0].text_content().strip()==item
 nextlink=tr[3].find('a')
 target=nextlink.get('href')
 text=nextlink.text
 nextlink.set('href','#retry-'+item);nextlink.text='Retry '+item
 part+=f'<article id="retry-{item}"><h3>After {item} · {titles[k]}</h3><p>{esc(question)}</p><details><summary>Check reasoning</summary><p>{esc(answer)}</p><a href="../{pack}#c{k}">Review {k}</a> · <a href="{work}#page={list(tasks).index(k)+1}">Worksheet</a> · <a href="{target}">Transfer to {text}</a></details></article>'
sec.addprevious(frag(part+'</section>'))
save(review/'index.html',serialize(b))
def booklet():
 pages=[]
 answers=[]
 predictions=read(tools/'predict5.txt').splitlines()
 for i,(k,(task,solution)) in enumerate(tasks.items(),1):
  ask,see,why,eq,change,answer,trap=notes[k]
  src=images[k][-1 if k in ['3.1','6.2','5.5'] else 0][1]
  pages.append(f'<main><small>KEVIN   /   PHYSICS 30     ·     {k}</small><h1>{titles[k]}</h1><p>Cover the diagram for part 1. Check your reasoning on page {21+(i-1)//4}.</p><h3>1   Predict</h3><p>{esc(ask)}</p><div></div><h3>2   Read and mark the figure</h3><p>{esc(task)}</p><img src="{src}"><div></div><h3>3   Change one condition</h3><p>{esc(change)}</p><div></div></main>')
  answers.append(f'<section><h3>{i:02}   /   {titles[k]}</h3><p><b>1</b>   {esc(predictions[i-1])} {esc(why)}</p><p><b>2</b>   {esc(solution)}</p><p><b>3</b>   {esc(answer)}</p></section>')
 for n in range(0,20,4):pages.append('<main class="key"><small>KEVIN   /   PHYSICS 30     ·     SOLUTIONS</small><h1>Reasoning for worksheets '+str(n+1)+'–'+str(n+4)+'</h1>'+''.join(answers[n:n+4])+'</main>')
 return '''<!doctype html><meta charset="utf-8"><title>Kevin / Physics 30 / Concept practice</title><style>
 body{font:12pt/1.38 Arial;color:#193950;margin:0}small,h3{color:#006c64;font-weight:bold}small{letter-spacing:1.5px}
 main+main{break-before:page}h1{font: bold 23pt Georgia;margin:10px 0 15px}h3{font-size:13pt;margin:16px 0 5px}p{margin:5px 0}img{display:block;width:100%;height:59mm;object-fit:contain;margin:8px 0}
 div{height:25mm;border-bottom:1px solid #b7ccd2;position:relative}div:before,div:after{display:block;content:'';height:8mm;border-bottom:1px solid #b7ccd2}
 .key{font-size:10.5pt;line-height:1.32}section{border-top:1px solid #b9cdd0;margin-top:12px}section h3{margin-top:9px;font-size:12pt}b{color:#00766b;margin-right:7px}
 </style>'''+''.join(pages)
def printbook(page,path,label):
 page.pdf(path=str(path),format='A4',print_background=True,display_header_footer=True,header_template='<span></span>',footer_template=f'<div style="font:9px Arial;color:#486477;width:100%;margin:0 17mm">KEVIN   /   PHYSICS    ·    {label}    /    V5 <span style="float:right"><span class="pageNumber"></span>  /  <span class="totalPages"></span></span></div>',margin=dict(top='14mm',bottom='17mm',left='17mm',right='17mm'),outline=True,tagged=True)
with sync_playwright() as p:
 browser=p.chromium.launch(channel='chrome')
 page=browser.new_page()
 page.goto((out/pack).as_uri())
 page.evaluate("""() => {
 document.querySelectorAll('.chapter > .meta').forEach(e=>{if(e.textContent.includes('Open original chapter'))e.textContent='Open the companion HTML for workbook links and original question diagrams.'})
 document.querySelectorAll('nav,.online,.lab5,.question details:not(.solution),#index,#resources,#search,#result,.master,label[for=search],.question a,.v4start a').forEach(e=>e.remove())
 document.querySelectorAll('.v4start p').forEach(e=>{if(!e.textContent.replace(/[ ·]/g,''))e.remove()})
 document.querySelectorAll('details').forEach(e=>e.open=true)
 document.querySelectorAll('.question details.solution').forEach(e=>e.open=true)
 document.querySelectorAll('.solution summary').forEach(e=>e.remove())
 document.querySelectorAll('a[href]').forEach(e=>{if(!e.getAttribute('href').startsWith('#'))e.removeAttribute('href')})
 }""")
 page.evaluate("document.querySelectorAll('.v4start p').forEach(e=>{if(e.textContent.includes('Reading sequence'))e.textContent='Use the PDF bookmarks for chapters and concepts. Open the companion HTML for interactive experiments and original questions.'})")
 printbook(page,out/guide,'STUDY GUIDE')
 page.set_content(booklet(),wait_until='load')
 assert page.evaluate('[...document.images].every(i=>i.naturalWidth>0)')
 printbook(page,review/work,'CONCEPT PRACTICE')
 browser.close()
for fn in [out/guide,review/work]:
 with pdf.open(fn) as d:
  if fn==out/guide:
   toc=[[1,'Physics 30 • Study guide',1],[1,'Illustrated concepts',2]]
   for level,title,pnum in d.get_toc():
    if re.match(r'^\d\. ',title) or title in ['Labs and experimental thinking','Source notes and scope']:toc.append([1,title,pnum])
    elif re.match(r'^\d\.\d ',title):toc.append([2,title,pnum])
   assert sum(level==2 for level,_,_ in toc)==45
   for level,title,pnum in toc:
    if level!=2:continue
    k=title.split()[0]
    page=d[pnum-1]
    y=next(b[1] for b in page.get_text('blocks') if 'COMPLETEDSUMMARY' in b[4].replace(' ',''))
    rect=pdf.Rect(424,y-3,540,y+14)
    assert not page.get_text('words',clip=rect),title
    page.insert_text((430,y+9),f'Watch animation {k}',fontname='hebo',fontsize=10,color=(.03,.39,.37))
    page.draw_line((430,y+11),(527,y+11),color=(.03,.39,.37),width=.55)
    page.insert_link({'kind':pdf.LINK_URI,'from':rect,'uri':f'https://davidse63.github.io/IBPhysics30/animations/#{k}'})
  else:
   assert len(d)==25
   toc=[[1,f'{i:02}  {titles[k]}',i] for i,k in enumerate(tasks,1)]+[[1,'Answers '+str(i)+'–'+str(i+3),21+j] for j,i in enumerate(range(1,21,4))]
  d.set_toc(toc)
  d.saveIncr()
  print(fn,len(d),len(d.get_toc()))
start=read(root/'START_HERE_v4.html').replace('_v4.','_v5.').replace('Current illustrated learning guide','Illustrated study guide · v5').replace('<h2>Other materials',f'<section><h2>Physics practice</h2><p><a href="output/{pack}#experiments">Seven interactive experiments</a></p><p><a href="output/final_review/{work}">20 worksheets and answer key</a></p></section><h2>Other materials').replace('Previous guide editions</a>','Older editions</a> · <a href="START_HERE_v4.html">v4 guide</a>')
start=start.replace('<section class="final-review">',read(tools/'diploma_entry.html')+'<section class="final-review">')
save(root/'START_HERE.html',start.replace('</h1>','</h1><p class="animation-entry"><a href="animations/index.html#directory" style="display:block;background:#096761;color:white;padding:14px 22px;border-radius:10px;text-decoration:none;font-weight:700"><span aria-hidden="true">▶  </span>Explore all 45 animations</a></p>'))



