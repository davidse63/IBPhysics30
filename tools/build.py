from pathlib import Path
import re,json,csv,html,hashlib
from urllib.parse import quote
import pymupdf as fitz
from content import chapters,concepts
from exams import questions

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'output'; OUT.mkdir(exist_ok=True)
ASSETS=OUT/'exam_pages';ASSETS.mkdir(exist_ok=True)
def esc(s):return html.escape(str(s))
def link(path,page=None):
    s=quote('../'+str(Path(path).relative_to(ROOT)).replace('\\','/'),safe='/')
    return s+(f'#page={page}' if page else '')
def qid(q):return f"TZ{q['zone']}_P{q['paper']}_Q{q['number']}"
def label(q):return f"2025 TZ{q['zone']} / Paper {q['paper']} / Q{q['number']}"
def route_parts(q):
    return [s.strip() for s in re.split(r' (?=\([a-e]\)|PATTERN:)',q['route']) if s.strip()]

exammeta={}
for zone in [1,2,3]:
 for paper in ['1A','1B','2']:
    path=ROOT/f'sources/934 AM/Physics_paper_{paper}_TZ{zone}_SL.pdf'
    doc=fitz.open(path);starts=[]
    for i,p in enumerate(doc):
      if i<2:continue
      for m in re.finditer(r'(?m)^\s*(\d+)\.\s*(?:\n|\t)',p.get_text()):
        starts.append((int(m[1]),i+1))
    expected=25 if paper=='1A' else {('1B',1):3,('1B',2):2,('1B',3):2,('2',1):6,('2',2):5,('2',3):6}[paper,zone]
    assert [n for n,p in starts]==list(range(1,expected+1)),(zone,paper,starts)
    for k,(n,p) in enumerate(starts):
      last=starts[k+1][1] if k+1<len(starts) else len(doc)
      if k+1<len(starts) and last>p:last-=1
      pages=[i for i in range(p,last+1) if 'Please do not write on this page' not in doc[i-1].get_text()]
      exammeta[zone,paper,n]=dict(path=path,pages=pages)
    for i,p in enumerate(doc):
      if i<2 or 'Please do not write on this page' in p.get_text():continue
      dest=ASSETS/f'TZ{zone}_P{paper}_{i+1:02}.jpg'
      if not dest.exists():p.get_pixmap(matrix=fitz.Matrix(1.7,1.7)).pil_save(dest,quality=88)
    if paper=='1A':
      ms=fitz.open(str(path).replace('.pdf','_markscheme.pdf'))
      answerdict={int(m[1]):m[2] for m in re.finditer(r'(?m)^(\d+)\.\s*\n([A-D])\s*$',ms[-1].get_text())}
      assert len(answerdict)==25
      for q in questions:
        if q['zone']==zone and q['paper']==paper:q['official']=answerdict[q['number']];q['ms']=[3]
for q in questions:
    q.update(exammeta[q['zone'],q['paper'],q['number']]);q['id']=qid(q)
    q['ms_path']=Path(str(q['path']).replace('.pdf','_markscheme.pdf'))
    assert set(q['topics']) <= {c['id'] for c in concepts}

wbs={
 '1':ROOT/'sources/928 AM/chap 1 WM.pdf','2':ROOT/'sources/929 AM/chap 2 WM.pdf',
 '3':ROOT/'sources/930 AM/chap 3 WM.pdf','4':ROOT/'sources/932 AM/chap 4.pdf',
 '5':ROOT/'sources/932 AM (1)/chap 5 WM.pdf','6':ROOT/'sources/932 AM (1)/Chap 6 WM.pdf',
 '7':ROOT/'sources/933 AM/Chap 7 WM.pdf','8':ROOT/'sources/933 AM/Chap 8.pdf'}
section_map={'2.1':['2.1','2.2'],'2.2':['2.3'],'2.3':['2.4'],'2.4':['2.5'],
 '3.4':['3.4'],'3.5':['3.5'],'4.1':['4.1','4.2'],'4.2':['4.3'],'4.3':['4.3'],'4.4':['4.4'],'4.5':['4.5'],
 '5.1':['5.1','5.2'],'5.2':['5.3'],'5.3':['5.4','5.5'],'5.4':['5.6'],'5.5':['5.7'],
 '7.1':['7.1'],'7.2':['7.2'],'7.3':['7.3','7.4'],
 '8.1':['8.2','8.3'],'8.2':['8.4'],'8.3':['8.1','8.7'],'8.4':['8.6'],'8.5':['8.5'],'8.6':['8.7','8.8']}
for c in concepts:
    ch=c['id'].split('.')[0];c['refs']=[]
    if ch in wbs:
      doc=fitz.open(wbs[ch])
      for section in section_map.get(c['id'],[c['id']]):
        matches=[i+1 for i,p in enumerate(doc) if re.search(r'\b'+re.escape(section)+r'\s+Summary Notes',p.get_text())]
        assert matches,(c['id'],section)
        c['refs'].append(dict(path=wbs[ch],section=section,page=matches[0]))

intro=[
('What this pack covers','Eight Physics 30 workbook chapters, teacher GLO review sheets, teaching slides, lab materials, formula resources and the supplied 2025 IB SL papers. The exam set is one session in three timezone versions, not three different years. File names TZ1/TZ2/TZ3 are retained to avoid confusion. The eight-chapter structure follows the school workbook, not the full IB syllabus order.'),
('How to study one concept','Read the explanation and explain it aloud without looking. Work the example with the solution covered. Attempt the independent practice. Then open a linked original IB question, sketch a plan and try it before revealing the route. Finally compare with the supplied official markscheme. An answer letter alone does not show understanding.'),
('Three passes for long-term learning','Pass 1: chapters 1-8 in order, using workbook exercises after each concept. Pass 2: mix related models: energy with momentum, electric with magnetic forces, waves with photons. Pass 3: add the IB bridge and complete a fresh timezone paper under its printed instructions. Revisit errors after a day and again after a week; these intervals are suggestions, not an exam timetable.'),
('A repeatable solving routine','1. Name the system and draw the situation. 2. List knowns and unknowns in SI units. 3. Choose the physical principle and state its conditions. 4. Write a symbolic equation before numbers. 5. Solve with guard digits. 6. Check units, sign, direction, scale and significant figures. For explain questions, connect a physical cause to its consequence.'),
('Choosing the model','Force changes motion: sum F=ma. A short force pulse: impulse=change in momentum. A brief isolated collision: conserve total momentum. Speed versus distance/height: use work and energy. Uniform plates: E=V/d, then qE=ma or energy. Magnetic bending: qvB supplies inward force. Repeated bright/dark regions: phase and path difference. Discrete colours: energy gaps. Nuclear reaction: balance particles and compare masses.'),
('Mastery and error tracking','Tick a concept only when you can explain it and solve two fresh questions without hints. Use Error_Log.csv: record the trigger, the mistaken idea, the corrected rule, and a fresh question to retry. Useful error tags: MODEL, DIAGRAM, SIGN, UNIT, GRAPH, ALGEBRA, PRECISION, EXPLANATION. A correct result reached with incorrect reasoning still needs repair.'),
('How sources and solutions are presented','All teaching explanations, examples and solving routes here are newly written. Original exam pages are attached in the HTML so their diagrams remain intact. Page references mean physical PDF pages, including cover/licence pages, rather than printed page numbers. Official multiple-choice letters are extracted from the supplied markschemes. Worked routes are teaching explanations, not verbatim examiner text. Supplementary textbook answer libraries are indexed; this pack does not independently verify every answer in those libraries.'),
]
labs=[
('Lab planning and reporting','The supplied lab-rubric slides organize work as Design (SK1), Analysis (SK2), Evaluation (SK3), Communication (SK4). State an investigable question, identify manipulated/responding/controlled variables, justify ranges and repetitions, draw labelled apparatus, and state model assumptions. Raw tables need units and uncertainties. Show one sample calculation, suitable transformed graphs and a conclusion consistent with uncertainty. An evaluation should name a specific limitation, its effect and a practical improvement, not only say human error.'),
('Momentum lab: what to calculate','Source: Linear Momentum Lab 2020.pdf, PDF pp1-3, plus Linear momentum table template.xlsx. Calculate speeds from measured positions and times on each side of impact. For the two-cart system use p_before=m_large u and p_after=(m_large+m_small)v. Compare across repeated trials, including uncertainty; a p_after against p_before plot ideally has gradient 1 and intercept 0. The described masses are 0.37445 kg and 0.18914 kg, but use the actual trial masses if different. Evaluate track slope, friction, video timing and spatial calibration. Convert cm to m. Do not invent missing video measurements.'),
('Electrostatics lab: the scale measures force','Source: Electrostatics Lab.pdf, PDF pp1-3, and Electostatics Labs Analysis and Evaluation.docx. The displayed mass change is a force proxy: F=delta_m g, after appropriate baseline correction and conversion from grams to kilograms. Use centre-to-centre sphere separation. Plot F against 1/r^2. If charges are equal and stable, gradient=kq^2; then q=sqrt(gradient/k) and excess-electron number=abs(q)/e. Returning to 40/50 cm tests drift with time: falling charge during collection can produce a systematic trend. Repeat and examine the sequence rather than assuming constant charge. The analysis document mentions a second Coulomb-constant lab, but a separate full procedure/data set for that lab is not included in these downloads.'),
('Magnetism lab: geometry is part of the model','Source: Magnetism Lab Design.pdf, PDF pp1-4, and Common Data - Magnetism Fall 2024.xlsx. With solenoid field perpendicular to the horizontal Earth field, tan(theta)=B_solenoid/B_H when theta is measured from magnetic north. If B_solenoid=C I, plot tan(theta) against I; gradient=C/B_H. The supplied design places the compass at the mouth yet assumes the interior formula B=mu0 n I. That is a model limitation: an ideal long air-core solenoid has an on-axis field near an open end about half its deep-interior value. Compass geometry, finite length and nearby magnetic material also matter. A horizontal compass estimates B_H, so do not automatically compare it with a quoted TOTAL Earth-field magnitude. Treat the design assumptions as items to evaluate, not exact facts. This differs from the angle convention in IB TZ1 Paper 1B Q3.'),
('Paper 1B practice','All seven supplied Paper 1B main questions are indexed in the concept sections. Practise measurement technique, uncertainty propagation, straightening a relation, slope units, error bars, valid conclusions and specific procedural improvements. Use the original graphs: numbers extracted from a PDF cannot replace reading axes and geometry.'),
]
notes=[
('Year and assessment information','The downloaded course outline is labelled 2025-2026 although the B2L course export is 2026-2027. physics-30-info-2025.pdf is an Alberta Physics 30 examination resource, separate from the IB papers. Their dates, school schedules and weightings have not been assumed to be current.'),
('Answer-book and edition matching','Answers WM.pdf is the workbook Appendix A. Pearson, Cutnell/Johnson, College Physics 2e and the momentum chapter are separate resources. Use the matching textbook edition and chapter/problem statement; a shared chapter number is not sufficient to match a solution.'),
('Small source inconsistencies to watch','The lab-rubric slides 8-9 call some responding/controlled variables manipulated; follow the definitions and the labels in slides 4-6. The workbook example of 40 000 m implies a precision convention that plain whole-number notation does not communicate unambiguously; write scientific notation. One supplied TZ2 Paper 1B markscheme has an HL heading despite its SL filename and matching question content. The TZ3 Paper 1B final marking page also carries a differing footer code; the double-slit content matches its question. These are retained as source issues, not silently edited.'),
('Coverage limits','This is a concept-led study pack with all 99 supplied IB main questions mapped and explained. It is not a complete worked solution to every school-workbook and textbook exercise, nor evidence that every topic has equal exam frequency. The IB bridge covers the additional models needed for this particular paper set. One exam session is too small a sample for reliable topic-frequency predictions.'),
]

def qcard(q,cid):
    pages=q['pages'];key=q['id']+'_'+cid.replace('.','_')
    original=''.join(f'<figure><figcaption>Original question page - PDF p{p}</figcaption><a href="{link(q["path"],p)}" target="_blank"><img loading="lazy" src="exam_pages/TZ{q["zone"]}_P{q["paper"]}_{p:02}.jpg" alt="{esc(label(q))}, original PDF page {p}"></a></figure>' for p in pages)
    refs=' '.join(f'<a href="{link(q["ms_path"],p)}" target="_blank">markscheme PDF p{p}</a>' for p in q['ms'])
    ans=f'<p class="answer">Official answer: {q["official"]}</p>' if q['paper']=='1A' else ''
    route=''.join(f'<p>{esc(s)}</p>' for s in route_parts(q))
    return f'<div class="question" id="{key}"><h4>{esc(label(q))}: {esc(q["title"])}</h4><p class="meta">Original PDF pages {", ".join(map(str,pages))} | <a href="{link(q["path"],pages[0])}" target="_blank">Open original PDF</a></p><details><summary>Open original question and diagrams</summary>{original}</details><details class="solution"><summary>Reveal solving route and answer</summary>{ans}{route}<p>{refs}</p></details></div>'

def role(p):
    n=p.name.lower()
    if p.suffix=='.html':return 'B2L export table of contents'
    if 'markscheme' in n:return 'Official IB answer / marking reference'
    if n.startswith('physics_paper'):return '2025 IB SL examination paper'
    if p.name.startswith('GLO'):return 'Scanned teacher concept/review notes; OCR used as an aid'
    if p.suffix in ['.pptx','.ppsx']:return 'Teaching slides / lab-rubric guidance'
    if p.suffix=='.xlsx':return 'Lab data / analysis template; preserve original'
    if re.match(r'chap ?\d',n):return 'Main workbook chapter'
    if 'formula' in n or 'booklet' in n:return 'Formula and data reference'
    if 'outline' in n:return 'Older course outline; dates not assumed current'
    if 'lab' in n:return 'Lab procedure / analysis guidance'
    if 'solutions' in n or 'answer' in n or 'ism-' in n:return 'Supplementary answer library; match book and edition'
    if 'info-2025' in n:return 'Alberta Physics 30 assessment information (2025)'
    return 'Supplementary teaching / textbook resource'

allfiles=sorted(p for p in (ROOT/'sources').rglob('*') if p.is_file())
inventory=json.loads((ROOT/'working/inventory.json').read_text(encoding='utf8'))
invmap={str(Path(r['path'])).replace('\\','/'):r for r in inventory}
with (OUT/'Source_Inventory.csv').open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.writer(f);w.writerow(['File','Role','PDF pages or slides','Bytes','SHA256'])
 for p in allfiles:
  r=invmap.get(str(p.relative_to(ROOT)).replace('\\','/'),{})
  w.writerow([str(p.relative_to(ROOT)),role(p),r.get('pages',''),p.stat().st_size,hashlib.file_digest(p.open('rb'),'sha256').hexdigest()])
with (OUT/'IB_Question_Index.csv').open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.writer(f);w.writerow(['ID','Session','Concepts','Topic','Original file','Physical PDF pages','Official MC letter','Markscheme file','Markscheme PDF pages','Teaching route'])
 for q in questions:w.writerow([q['id'],'2025',', '.join(q['topics']),q['title'],str(q['path'].relative_to(ROOT)),', '.join(map(str,q['pages'])),q.get('official',''),str(q['ms_path'].relative_to(ROOT)),', '.join(map(str,q['ms'])),q['route']])
with (OUT/'Error_Log.csv').open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.writer(f);w.writerow(['Date','Concept / question ID','My first attempt','Error tag','Correct physical rule','What clue should trigger this rule?','Fresh retry question','Retried without hints?','Next review'])

style='''*{box-sizing:border-box}html{scroll-behavior:smooth}body{margin:0;color:#243247;background:#f5f7fa;font:17px/1.65 Segoe UI,Arial,sans-serif}a{color:#086b7a;text-underline-offset:3px}nav{position:fixed;inset:0 auto 0 0;width:260px;padding:28px 20px;background:#102b3e;color:white;overflow:auto}nav a{display:block;color:#dcebf0;text-decoration:none;padding:7px 0;font-size:14px}nav strong{font-size:24px}main{max-width:1100px;margin-left:260px;padding:45px 52px}header{border-bottom:4px solid #dd9b36;padding-bottom:30px;margin-bottom:35px}h1{font-size:42px;line-height:1.15;color:#102b3e;margin:12px 0}h2{font-size:29px;color:#102b3e;margin-top:45px}h3{font-size:23px;line-height:1.3;color:#102b3e}h4{font-size:18px;line-height:1.45}.eyebrow{letter-spacing:2px;text-transform:uppercase;color:#8b5b19;font-size:13px}.concept{background:white;padding:26px 30px;border:1px solid #dce3e9;border-radius:10px;margin:25px 0;scroll-margin-top:20px}.meta,figcaption{font-size:13px;color:#536578}.formula,.example{padding:15px 20px;background:#eef5f7;border-left:4px solid #237f8c}.life{color:#4d5c37}.pattern{padding:14px 18px;background:#fff6e6;border-left:4px solid #dd9b36}.question{margin:20px 0;border-top:1px solid #d9e2e7;padding-top:8px}.question h4{margin:12px 0}details{margin:10px 0;padding:12px 16px;border:1px solid #d7e1e6;border-radius:6px}summary{cursor:pointer;color:#076775;font-weight:600}details[open]>summary{margin-bottom:12px}.solution{background:#f6faf7}figure{margin:15px 0}figure img{width:100%;height:auto;background:white;border:1px solid #ddd}input[type=search]{width:100%;padding:12px;border-radius:5px;border:1px solid #c9d8df;margin:20px 0;font-size:16px}input[type=checkbox]{width:18px;height:18px;vertical-align:middle;margin-right:9px}label.master{font-size:14px;color:#536578}table{border-collapse:collapse;width:100%;font-size:14px;background:white}td,th{border:1px solid #d5dfe5;padding:9px;text-align:left;vertical-align:top}th{background:#e6eef2}.scroll{overflow:auto}.bridge{background:#fff5e4;padding:18px 22px;border-radius:8px}.answer{font-weight:bold;color:#1e6550}.toolbar a,.toolbar button{display:inline-block;padding:8px 13px;background:#e7f0f3;border:1px solid #becfd8;border-radius:5px;color:#173d4e;text-decoration:none;font-size:14px;cursor:pointer;margin:4px}.muted{color:#627184}.diagram{width:100%;max-width:760px;height:auto}footer{font-size:13px;color:#536578;margin-top:40px}@media(max-width:900px){nav{position:static;width:100%}nav a{display:inline-block;margin-right:18px}main{margin-left:0;padding:24px 18px}h1{font-size:32px}.concept{padding:20px}}@media print{nav,.toolbar,input[type=search],.master{display:none}main{margin:0;padding:0;max-width:none}body{font-size:11pt;background:white}.concept{border:0;padding:0;break-inside:auto}h2,h3,h4{break-after:avoid}.question{break-inside:auto}details{display:block}figure{break-inside:avoid}figure img{max-height:22cm;object-fit:contain}a{color:inherit}header{break-after:page}}'''

nav='<nav><strong>Kevin / Physics</strong><p>Understand. Practise. Explain.</p><a href="#start">Start here</a>'+''.join(f'<a href="#chapter{n}">{n}. {esc(t)}</a>' for n,t,_ in chapters)+'<a href="#labs">Labs and Paper 1B</a><a href="#index">All 99 exam questions</a><a href="#resources">Source library</a><a href="#notes">Source notes</a></nav>'
parts=[f'<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Kevin - Physics 30 and IB Study Pack</title><style>{style}</style>{nav}<main>',
 '<header id="start"><div class="eyebrow">Physics 30 / IB SL • Personal study edition • 11 December 2026</div><h1>Make the physics<br>make sense.</h1><p>Eight school chapters. An IB bridge. Original questions, clear solving routes and room to think first.</p><p class="meta">45 concept guides • 45 worked examples + 45 independent checks • 75 multiple-choice questions + 24 structured main questions</p><div class="toolbar"><a href="Kevin_Physics_Study_Guide.pdf">Printable study guide (PDF)</a><a href="IB_Question_Index.csv">Question index (CSV)</a><a href="Error_Log.csv">Error log template</a><button onclick="window.print()">Print this page</button></div></header>',
 '<section><h2>Start with a method</h2>'+''.join(f'<h3>{esc(t)}</h3><p>{esc(b)}</p>' for t,b in intro)+'</section>',
 '<label for="search"><strong>Find a concept, an exam ID, or a keyword</strong></label><input id="search" type="search" placeholder="Try momentum, uncertainty, photoelectric, or TZ2_P2_Q3"><p id="result" aria-live="polite" class="meta"></p>']
for n,title,desc in chapters:
    cs=[c for c in concepts if c['id'].startswith(n+'.')]
    parts.append(f'<section class="chapter" id="chapter{n}"><h2>{n}. {esc(title)}</h2><p class="{"bridge" if n=="9" else "muted"}">{esc(desc)}</p>')
    if n in wbs:parts.append(f'<p class="meta"><a target="_blank" href="{link(wbs[n])}">Open original chapter workbook</a> · Find matching worked answers in the source library.</p>')
    parts.append('<p>'+ ' · '.join(f'<a href="#c{c["id"]}">{c["id"]} {esc(c["title"])}</a>' for c in cs)+'</p>')
    for c in cs:
      parts.append(f'<article class="concept" id="c{c["id"]}"><label class="master"><input type="checkbox" data-concept="{c["id"]}">I can explain this and solve two fresh questions.</label><h3>{c["id"]} {esc(c["title"])}</h3><p>{esc(c["explain"])}</p><div class="formula"><strong>Equations and conditions</strong><p>{esc(c["formula"])}</p></div><p class="life"><strong>In everyday life:</strong> {esc(c["life"])}</p><div class="example"><strong>Worked example</strong><p>{esc(c["example"])}</p></div><p><strong>Your turn:</strong> {esc(c["practice"])}</p><details><summary>Check your practice answer</summary><p>{esc(c["answer"])}</p></details><p class="pattern">{esc(c["pattern"])}</p>')
      if c['refs']:parts.append('<p class="meta">School source: '+'; '.join(f'<a target="_blank" href="{link(r["path"],r["page"])}">Workbook {r["section"]}, PDF p{r["page"]}</a>' for r in c['refs'])+'</p>')
      qs=[q for q in questions if c['id'] in q['topics']]
      if qs:
       parts.append('<h4>Apply this concept to the supplied IB papers</h4>')
       parts.extend(qcard(q,c['id']) for q in qs)
      else:parts.append('<p class="meta">No direct question for this specific concept in the supplied IB set. Use the linked workbook section and the independent practice above.</p>')
      parts.append('</article>')
    parts.append('</section>')
parts.append('<section id="labs"><h2>Labs and experimental thinking</h2>'+''.join(f'<h3>{esc(t)}</h3><p>{esc(b)}</p>' for t,b in labs)+'</section>')
parts.append('<section id="index"><h2>Every supplied IB main question</h2><p>Each row opens its first concept placement. Other concept IDs show useful connections. Original subparts remain together; long-question routes address their separate models. Count: 75 Paper 1A + 7 Paper 1B + 17 Paper 2 = 99.</p><div class="scroll"><table><thead><tr><th>Question</th><th>Concept(s)</th><th>What it tests</th><th>Original PDF</th></tr></thead><tbody>')
for q in questions:
 key=q['id']+'_'+q['topics'][0].replace('.','_')
 parts.append(f'<tr><td><a href="#{key}">{esc(q["id"])}</a></td><td>{esc(", ".join(q["topics"]))}</td><td>{esc(q["title"])}</td><td><a target="_blank" href="{link(q["path"],q["pages"][0])}">p{", ".join(map(str,q["pages"]))}</a></td></tr>')
parts.append('</tbody></table></div></section><section id="resources"><h2>Original source library</h2><p>All original ZIP files remain in the project root. Their extracted contents remain in sources/. These links require the output and sources folders to stay in their current relative positions. No internet connection is needed. CSV inventory includes checksums for every extracted file.</p><div class="toolbar"><a href="Source_Inventory.csv">Download source inventory</a></div><div class="scroll"><table><tr><th>Original file</th><th>Use it for</th></tr>')
for p in allfiles:parts.append(f'<tr><td><a target="_blank" href="{link(p)}">{esc(p.parent.name+" / "+p.name)}</a></td><td>{esc(role(p))}</td></tr>')
parts.append('</table></div></section><section id="notes"><h2>Source notes and scope</h2>'+''.join(f'<h3>{esc(t)}</h3><p>{esc(b)}</p>' for t,b in notes)+'</section><footer>Prepared for Kevin using the user-supplied B2L downloads. Original files retained. Topic numbers in this guide are study-guide numbers; linked workbook section numbers may differ.</footer>')
script='''<script>
const boxes=[...document.querySelectorAll('[data-concept]')];
for(const box of boxes){try{box.checked=localStorage.getItem('kevin-physics-'+box.dataset.concept)==='yes'}catch(e){}box.addEventListener('change',()=>{try{localStorage.setItem('kevin-physics-'+box.dataset.concept,box.checked?'yes':'no')}catch(e){}})}
const search=document.querySelector('#search');search.addEventListener('input',()=>{const value=search.value.toLowerCase().trim();let count=0;for(const card of document.querySelectorAll('.concept')){const matched=!value||(card.textContent+' '+card.id+' '+[...card.querySelectorAll('.question')].map(q=>q.id).join(' ')).toLowerCase().includes(value);card.hidden=!matched;if(matched)count++}for(const chapter of document.querySelectorAll('.chapter'))chapter.hidden=![...chapter.querySelectorAll('.concept')].some(c=>!c.hidden);document.querySelector('#result').textContent=value?count+' matching concept guides. Clear search to restore all chapters.':''});
window.addEventListener('hashchange',()=>{if(search.value){search.value='';search.dispatchEvent(new Event('input'))}const target=document.getElementById(decodeURIComponent(location.hash.slice(1)));if(target)target.scrollIntoView()});
</script>'''
parts.append(script+'</main></html>')
(OUT/'Kevin_Physics_Study_Pack.html').write_text('\n'.join(parts),encoding='utf8')

# Printable companion: teaching notes and routes; original diagram pages stay in HTML/PDF sources.
from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer,PageBreak,Table,TableStyle,KeepTogether
from reportlab.lib.styles import getSampleStyleSheet,ParagraphStyle
from reportlab.lib import colors
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.enums import TA_LEFT
pdfmetrics.registerFont(TTFont('Guide','C:/Windows/Fonts/arial.ttf'))
pdfmetrics.registerFont(TTFont('GuideBold','C:/Windows/Fonts/arialbd.ttf'))
pdfmetrics.registerFontFamily('Guide',normal='Guide',bold='GuideBold',italic='Guide',boldItalic='GuideBold')
styles=getSampleStyleSheet()
for name in ['Normal','BodyText']:
 styles[name].fontName='Guide';styles[name].fontSize=10;styles[name].leading=14;styles[name].spaceAfter=8
for name,size in [('Title',32),('Heading1',23),('Heading2',16),('Heading3',12)]:
 styles[name].fontName='GuideBold';styles[name].fontSize=size;styles[name].leading=size*1.25;styles[name].textColor=colors.HexColor('#102b3e');styles[name].spaceAfter=10
 styles[name].keepWithNext=True
styles.add(ParagraphStyle(name='SmallNote',fontName='Guide',fontSize=8,leading=11,textColor=colors.HexColor('#566778'),spaceAfter=8))
styles.add(ParagraphStyle(name='FormulaBox',parent=styles['BodyText'],backColor=colors.HexColor('#edf4f7'),borderPadding=9,spaceBefore=7,spaceAfter=15))
styles.add(ParagraphStyle(name='PatternBox',parent=styles['BodyText'],backColor=colors.HexColor('#fff4e1'),borderPadding=8,spaceBefore=7,spaceAfter=14))
story=[]
def para(t,style='BodyText'):
 p=Paragraph(esc(t),styles[style]);story.append(KeepTogether([p]) if style in ['PatternBox','FormulaBox'] else p)
def note_next(t):story.append(Paragraph(esc(t),ParagraphStyle('note_next',parent=styles['SmallNote'],keepWithNext=True)))
def head(t,level=2):para(t,'Heading'+str(level))
def textblock(title,body):head(title,3);para(body)
para('KEVIN / PHYSICS 30 + IB SL','SmallNote');para('Make the physics\nmake sense.'.replace('\n',' '),'Title')
para('A concept-led guide for long-term revision','Heading2');para('11 December 2026','SmallNote')
para('Eight school chapters | 45 concepts | 45 worked examples | 45 independent checks | All 99 supplied IB main questions mapped')
para('Use Kevin_Physics_Study_Pack.html for the original question images, searchable concept cards and fold-away solutions. This printable companion includes teaching explanations and routes. Original question wording and diagrams remain in the linked supplied PDFs; have the original question open while working.')
head('Contents',1)
for n,t,d in chapters:para(f'{n}. {t}')
para('Then: lab guidance, independent-practice answers, question locator, source notes.')
story.append(PageBreak());head('Start with a method',1)
for t,b in intro:textblock(t,b)
for n,title,desc in chapters:
 story.append(PageBreak());head(f'{n}. {title}',1);para(desc)
 for c in [c for c in concepts if c['id'].startswith(n+'.')]:
  concept_start=len(story)
  head(c['id']+' '+c['title'],2);para(c['explain']);para('Equations and conditions: '+c['formula'],'FormulaBox')
  para('In everyday life: '+c['life']);textblock('Worked example',c['example']);para('Your turn: '+c['practice']);para(c['pattern'],'PatternBox')
  if c['refs']:para('School source: '+'; '.join(f'{r["path"].name}, section {r["section"]}, physical PDF p{r["page"]}' for r in c['refs']),'SmallNote')
  qs=[q for q in questions if c['id'] in q['topics']]
  for q in qs:
   if q['topics'][0]!=c['id']:
    para('Connected IB problem: '+label(q)+'. Full route appears under concept '+q['topics'][0]+'.','SmallNote');continue
   head(label(q)+' - '+q['title'],3)
   note_next('Original physical PDF pages '+', '.join(map(str,q['pages']))+'; markscheme physical PDF pages '+', '.join(map(str,q['ms']))+'.')
   if q['paper']=='1A':note_next('Official answer: '+q['official'])
   for part in route_parts(q):para(part)
  if not qs:
   para('No direct problem for this specific concept in the supplied IB set. Use the workbook section and independent practice.','SmallNote')
story.append(PageBreak());head('Labs and experimental thinking',1)
for t,b in labs:textblock(t,b)
story.append(PageBreak());head('Independent-practice answer key',1)
para('Try each problem before using this key. The questions appear in the concept guides.')
for c in concepts:
 story.append(KeepTogether([Paragraph(esc(c['id']+' '+c['title']),styles['Heading3']),Paragraph(esc(c['answer']),styles['BodyText'])]))
story.append(PageBreak());head('IB question locator',1)
para('TZ labels match the downloaded filenames. All papers are from 2025. The HTML and CSV provide clickable question and marking references.')
data=[[Paragraph(x,styles['SmallNote']) for x in ['Question','Concepts','Topic']]]
for q in questions:data.append([Paragraph(esc(q['id']),styles['SmallNote']),Paragraph(', '.join(q['topics']),styles['SmallNote']),Paragraph(esc(q['title']),styles['SmallNote'])])
tab=Table(data,colWidths=[110,105,280],repeatRows=1,hAlign='LEFT');tab.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#e5eef3')),('GRID',(0,0),(-1,-1),0.3,colors.HexColor('#d5dfe5')),('VALIGN',(0,0),(-1,-1),'TOP'),('LEFTPADDING',(0,0),(-1,-1),6),('RIGHTPADDING',(0,0),(-1,-1),6)]));story.append(tab)
story.append(PageBreak());head('Source notes and scope',1)
for t,b in notes:textblock(t,b)
para('Full original-file inventory: Source_Inventory.csv. Exact question mappings and teaching routes: IB_Question_Index.csv. Personal error template: Error_Log.csv. All original ZIP files remain unchanged in C:/IBPhysics30.')
def footer(canvas,doc):
 canvas.saveState();canvas.setStrokeColor(colors.HexColor('#d2dde4'));canvas.line(48,40,547,40);canvas.setFont('Guide',8);canvas.setFillColor(colors.HexColor('#586b7a'));canvas.drawString(48,27,'Kevin / Physics 30 + IB SL | Concept guide and solving routes');canvas.drawRightString(547,27,str(doc.page));canvas.restoreState()
pdf=OUT/'Kevin_Physics_Study_Guide.pdf'
SimpleDocTemplate(str(pdf),pagesize=(595.28,841.89),rightMargin=48,leftMargin=48,topMargin=45,bottomMargin=55,title='Kevin - Physics 30 and IB Study Guide',author='Personal study materials').build(story,onFirstPage=footer,onLaterPages=footer)
(OUT/'README.txt').write_text('Start with Kevin_Physics_Study_Pack.html in a web browser.\nUse Kevin_Physics_Study_Guide.pdf for printing.\nKeep output/ beside sources/ so original file links work. All exam page images are stored in output/exam_pages/.\nIB_Question_Index.csv maps all 99 main questions. Source_Inventory.csv lists every extracted source. Error_Log.csv is a blank personal template.\nAll original ZIP files remain unchanged. No external upload or publication was performed.\n',encoding='utf8')
print(json.dumps(dict(concepts=len(concepts),questions=len(questions),source_files=len(allfiles),pdf_pages=len(fitz.open(pdf)),html_bytes=(OUT/'Kevin_Physics_Study_Pack.html').stat().st_size),indent=2))
