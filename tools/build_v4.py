"""Build the summary-first edition without executing or overwriting old generators."""
from pathlib import Path
import ast, copy, csv, html, json, re, runpy
from urllib.parse import quote
from lxml import html as LH, etree
import pymupdf
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, CondPageBreak, KeepTogether
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.graphics.shapes import Drawing, Line, Rect, Circle, String, PolyLine
from reportlab.graphics import renderSVG

BASE=Path('C:/IBPhysics30')
E=lambda x:html.escape(str(x))

def literals(path):
    result={}
    for node in ast.parse(path.read_text(encoding='utf8')).body:
        if isinstance(node,ast.Assign) and len(node.targets)==1 and isinstance(node.targets[0],ast.Name):
            try:result[node.targets[0].id]=ast.literal_eval(node.value)
            except (ValueError,TypeError):pass
    return result

PHYSICS_ROUTE=[
 ('Motion and interaction','Use forces to explain acceleration; use kinematics to connect positions, velocities and time.','First draw axes and the forces on one object. Constant-acceleration equations need constant acceleration.'),
 ('A short collision or explosion','Use momentum for the chosen system when external impulse is negligible.','Then classify the kinetic-energy change. Conserved momentum does not by itself mean an elastic collision.'),
 ('Speed, height, work or power','Use an energy account when transfers and state changes are known.','Energy is conserved overall; mechanical energy alone may decrease. A force diagram can still be needed to find friction or tension.'),
 ('Charged particles and fields','Use electric force qE; use magnetic force q(v cross B) only for the appropriate moving charge.','Electric forces can change speed; a magnetic force alone changes direction without doing work on a point charge.'),
 ('Light and matter','Choose rays for image geometry, waves for phase/interference, photons for discrete exchange.','These models answer different questions about the same light. Frequency connects wave behaviour to photon energy.'),
 ('Atoms, nuclei and particles','Use energy levels for spectra, nuclear bookkeeping for decay and mass-energy for reactions.','Electron transitions do not change the nucleus. Radioactive counts and half-life need statistical and background reasoning.'),
 ('Thermal and other IB bridge models','Follow the energy, matter and field processes; then choose heat, gas, circuit, oscillation or gravity models.','The bridge is selected from this supplied IB session; it is not a claim to cover every IB syllabus statement.')]
CHEM_ROUTE=[
 ('What particles and amounts are present?','Start with formulas, bonding, balanced equations, moles and concentrations.','This foundation is needed before energy, electron or equilibrium calculations.'),
 ('Where does energy go?','Use thermochemistry: system boundary, sign of Delta H, amount basis, then calorimetry or Hess reasoning.','An activation barrier controls a pathway; it is different from the energy difference between endpoints.'),
 ('Who gives and receives electrons?','Use redox roles and balanced half-reactions.','Cells separate the same processes into electrodes; current and time count electrons, while voltage measures energy per charge.'),
 ('How far does the reaction proceed?','Use equilibrium: composition versus rate, Q versus K, and a stoichiometric ICE table.','Do not use K alone as a percentage conversion. Initial amounts and the balanced reaction matter.'),
 ('Which acid-base stage is this?','Identify the species, do any essentially complete reaction first, then choose strong, weak, buffer or excess-reagent reasoning.','A titration passes through different models. Weak/strong and dilute/concentrated describe separate things.'),
 ('How does structure determine behaviour?','Read the carbon skeleton and functional groups; infer intermolecular forces, properties and reaction family.','A physical separation preserves molecules. A chemical reaction changes connectivity and must conserve atoms.')]

def teaching_diagrams():
    result={};ink=colors.HexColor('#183d4c');green=colors.HexColor('#227f75');red=colors.HexColor('#bb5639')
    def text(d,x,y,s,size=10,color=ink):d.add(String(x,y,s,fontName='KevinArial',fontSize=size,fillColor=color))
    def arrow(d,x1,y1,x2,y2,color=green):
        import math
        d.add(Line(x1,y1,x2,y2,strokeColor=color,strokeWidth=1.6))
        a=math.atan2(y2-y1,x2-x1)
        for delta in (-.45,.45):d.add(Line(x2,y2,x2-7*math.cos(a+delta),y2-7*math.sin(a+delta),strokeColor=color,strokeWidth=1.6))
    d=Drawing(499,185)
    for x,label in [(0,'CONDUCTION'),(170,'CONVECTION'),(340,'RADIATION')]:
        d.add(Rect(x+1,28,157,148,fillColor=colors.HexColor('#f0f7f6'),strokeColor=colors.HexColor('#c1d3d2')));text(d,x+10,156,label,10)
    for j in range(5):d.add(Circle(18+26*j,112,7,fillColor=red if j<2 else green,strokeColor=None))
    arrow(d,18,88,128,88,red);text(d,10,62,'Microscopic interactions',9);text(d,10,46,'No bulk material flow needed',8.5)
    for a in [(194,89,194,130),(194,130,292,130),(292,130,292,89),(292,89,194,89)]:arrow(d,*a)
    text(d,183,62,'Moving liquid or gas',9);text(d,183,46,'Bulk flow transports energy',8.5)
    d.add(Rect(350,89,15,48,fillColor=red,strokeColor=None));d.add(Rect(475,89,12,48,fillColor=green,strokeColor=None))
    for y in (99,114,129):
        d.add(PolyLine([(373,y),(383,y+5),(393,y),(403,y-5),(413,y),(423,y+5),(433,y),(443,y-5),(453,y)],strokeColor=red,strokeWidth=1.2));arrow(d,453,y,468,y,red)
    text(d,350,62,'Electromagnetic energy',9);text(d,350,46,'Can cross vacuum',8.5)
    text(d,2,9,'Three mechanisms; a real object can use several at once. Evaporation is a phase/mass-transfer process.',9)
    result[('Physics','9.1')]=(d,'Three heat-transfer mechanisms. The arrows show energy transfer or fluid circulation, not three exclusive kinds of cooling object.')
    d=Drawing(499,205);text(d,4,187,'ONE CHOSEN PARTICLE: POSITIVE q, MOTION TO THE RIGHT',10)
    arrow(d,12,104,150,104);text(d,18,116,'velocity v',10)
    for y in (38,156):d.add(Line(155,y,463,y,strokeColor=ink,strokeWidth=3))
    text(d,163,165,'positive plate',9);text(d,163,22,'negative plate',9)
    for x in (193,248,303,358,413):arrow(d,x,145,x,49,colors.HexColor('#829da1'))
    for x in (210,270,330,390,450):
        for y in (71,129):
            d.add(Line(x-3,y-3,x+3,y+3,strokeColor=ink));d.add(Line(x-3,y+3,x+3,y-3,strokeColor=ink))
    d.add(Circle(306,104,5,fillColor=red,strokeColor=None));arrow(d,306,104,306,61,red);arrow(d,306,104,306,148,green)
    text(d,315,62,'electric qE',9,red);text(d,315,144,'magnetic qvB',9,green)
    text(d,4,2,'Crosses: B into the page. Here qE and qvB oppose; undeflected motion requires v=E/B.',9)
    result[('Physics','4.3')]=(d,'A velocity selector in the stated geometry. Reverse charge reverses both force arrows; an arbitrary field arrangement does not guarantee cancellation.')
    d=Drawing(499,215);arrow(d,43,30,43,197,ink);arrow(d,43,30,476,30,ink)
    text(d,2,198,'Energy',9);text(d,298,10,'Reaction progress (not time)',9)
    d.add(PolyLine([(57,90),(125,90),(176,180),(218,90),(266,45),(453,45)],strokeColor=red,strokeWidth=2,fillColor=None))
    d.add(PolyLine([(57,90),(125,90),(176,135),(218,90),(266,45),(453,45)],strokeColor=green,strokeWidth=2,fillColor=None))
    text(d,61,76,'Reactants: 40 kJ',9);text(d,318,32,'Products: 10 kJ',9)
    text(d,187,179,'Uncatalysed peak: 100 kJ',9,red);text(d,188,128,'Catalysed peak: 70 kJ',9,green)
    text(d,300,104,'Delta H = -30 kJ',10);text(d,300,87,'Forward Ea: 60 -> 30 kJ',9);text(d,300,71,'Reverse Ea: 90 -> 60 kJ',9)
    result[('Chemistry','1.7')]=(d,'Same reactant and product levels, different barriers. The curve is an energy profile, not a temperature-versus-time graph.')
    import math
    d=Drawing(499,228);arrow(d,43,32,43,211,ink);arrow(d,43,32,480,32,ink);text(d,9,207,'pH',10);text(d,280,9,'NaOH added / mL',9)
    for ph in (2,4,6,8,10,12):
        y=32+ph*13;text(d,21,y-3,str(ph),9);d.add(Line(40,y,46,y,strokeColor=ink))
    points=[];ka=1.8e-5
    for j in range(301):
        v=j/10;nb=.1*v/1000;na=.0025;vol=(25+v)/1000
        # Ideal charge balance includes water and both acid forms through every titration stage.
        lo,hi=-14.,0.
        for _ in range(55):
            mid=(lo+hi)/2;h=10**mid;balance=h+nb/vol-1e-14/h-(na/vol)*ka/(h+ka)
            if balance>0:hi=mid
            else:lo=mid
        ph=-(lo+hi)/2;points.append((43+v*13.8,32+ph*13))
    d.add(PolyLine(points,strokeColor=green,strokeWidth=2))
    for v,ph,label in [(0,2.87,'Initial: weak acid'),(12.5,4.74,'Half: buffer'),(25,8.72,'Equivalence: A-'),(30,11.96,'Excess OH-')]:
        x=43+v*13.8;y=32+ph*13;d.add(Circle(x,y,3,fillColor=red,strokeColor=None));text(d,70 if v==0 else max(48,min(x-25,370)),46 if v==0 else y+10,label,8.5)
        text(d,x-7,20,str(v),8)
    text(d,54,205,'25.0 mL of 0.100 M HA; Ka=1.8 x10^-5; 0.100 M NaOH',9)
    result[('Chemistry','5.6')]=(d,'Ideal dilute-solution titration curve from acid balance and charge balance. The four marked stages have different governing species and pH models; the numerical table gives the useful stage approximations.')
    return result

CHAPTER_LINKS={
 'Physics':{
 '1':'Measurements support claims; graphs encode relationships; vectors organize directions. Forces explain acceleration, and energy gives an alternative account of motion. Waves provide the language needed for light later.',
 '2':'A force acting for a time supplies impulse. When external impulse is negligible, the total momentum of the system remains constant. Classify collisions by what happens to kinetic energy only after establishing the system.',
 '3':'Charge is the source property, electric field describes force per positive test charge, potential describes energy per charge, and force/energy determine motion. Keep these four quantities distinct.',
 '4':'Currents create magnetic fields; magnetic fields exert forces on moving charges and currents. Changing linked magnetic flux induces an emf whose effects oppose that change. These are three related processes, not interchangeable equations.',
 '5':'Begin with the common electromagnetic wave. Reflection/refraction describe paths, lenses and mirrors describe images, and interference/polarization reveal wave structure. Select the model from the observation.',
 '6':'Frequency determines the energy of one photon. Beam intensity also depends on how many photons arrive. Photoelectric emission and Compton scattering test different consequences of individual energy/momentum exchanges.',
 '7':'Experiments constrain atomic models. Discrete electronic energies explain spectra; matter-wave behaviour and probability replace literal electron orbits in the quantum model.',
 '8':'First distinguish electron change from nuclear change. Balance charge and nucleon number, then compare masses/energies. Decay rates, detector response and particle families answer different questions.',
 '9':'Group these extra models by their physical process: thermal energy/matter exchange, gas state changes, charge flow, periodic motion, gravitational/fluid forces and radiative balance. Reuse the mechanics and energy tools from Chapter 1.'},
 'Chemistry':{
 '0':'A name encodes composition or structure. Balanced formulas tell you which particles exist; mole ratios turn particle accounting into measurable masses and volumes. Bonding and intermolecular forces then connect particles to properties.',
 '1':'Choose the system before assigning an energy sign. Separate total heat, heat per mole, energy per mass and efficiency. Calorimetry measures an energy transfer; Hess and formation/bond methods infer reaction energy from other data.',
 '2':'Oxidation/reduction are paired electron accounts. Oxidation numbers diagnose the change, half-reactions balance it, reduction tables predict an allowed standard direction, and titration uses the balanced ratio to measure an amount.',
 '3':'Electrode names are fixed by the reaction: anode oxidation, cathode reduction. Cell mode determines electrode signs and energy direction. Distinguish voltage, current, total charge and stored capacity before calculating.',
 '4':'Dynamic equilibrium means equal forward and reverse rates, not equal concentrations. K describes a specified reaction at a specified temperature; Q compares the present state with that target. ICE tables enforce stoichiometric changes.',
 '5':'Acid-base equilibrium reuses Chapter 4. First classify acid/base roles and strength; next count any complete neutralization; finally identify the particles that remain. Their identities and proportions select the correct pH model.',
 '6':'Read a molecule in layers: carbon skeleton, bond order, functional groups, isomerism, intermolecular forces and reaction sites. Naming, physical properties and reactions become connected consequences of the same structure.'}}

def table_html(n):
    return f'<h4>{E(n["title"])}</h4><p><strong>Classification basis:</strong> {E(n["basis"])}</p><p class="scope"><strong>Scope and boundaries:</strong> {E(n["scope"])}</p><div class="scroll"><table><thead><tr><th>Category / case</th><th>Meaning / distinguishing feature</th><th>Conditions, consequence or recognition clue</th></tr></thead><tbody>'+''.join('<tr>'+''.join('<td>'+E(v)+'</td>' for v in row)+'</tr>' for row in n['rows'])+'</tbody></table></div>'

def summary_html(n):
    return '<section class="completed"><p class="eyebrow">Completed summary - read this first</p>'+table_html(n)+''.join(table_html(x) for x in n['extra'])+f'<h4>Why the categories fit together</h4><p>{E(n["reason"])}</p><div class="choose"><strong>How to recognize and select the model</strong><p>{E(n["decision"])}</p></div><p class="boundary"><strong>Common confusion / limit:</strong> {E(n["boundary"])}</p></section><h4>Connect the summary to the principle and examples</h4>'

CSS='''
.completed{background:#f0f7f6;border:1px solid #9bbfba;padding:20px;margin:20px 0}.completed h4{color:#155751}.completed table{background:white;font-size:15px}.scope{font-size:15px;color:#4e6165}.choose{background:#e1eeed;padding:12px 16px}.boundary{border-left:4px solid #c58b35;padding:10px 15px;background:#fff6e6}.chapter-map{background:#eaf0f8;padding:20px;margin:20px 0}.completed td:first-child{font-weight:600;width:24%}.completed td{width:38%}.v4start{background:#fff;padding:24px;border:2px solid #277f78}.v4start p{max-width:900px}h4{scroll-margin-top:20px}@media print{.completed{padding:9px}.completed table{font-size:10pt}.completed tr{break-inside:avoid}}'''

pdfmetrics.registerFont(TTFont('KevinArial','C:/Windows/Fonts/arial.ttf'))
pdfmetrics.registerFont(TTFont('KevinBold','C:/Windows/Fonts/arialbd.ttf'))
pdfmetrics.registerFontFamily('KevinArial',normal='KevinArial',bold='KevinBold',italic='KevinArial',boldItalic='KevinBold')
styles=getSampleStyleSheet()
for name in ['Normal','BodyText','Heading1','Heading2','Heading3','Title']:
    styles[name].fontName='KevinBold' if name.startswith('Heading') or name=='Title' else 'KevinArial'
styles['BodyText'].fontSize=10.4;styles['BodyText'].leading=15;styles['BodyText'].spaceAfter=8
styles['Heading1'].fontSize=22;styles['Heading1'].leading=28;styles['Heading1'].spaceAfter=14
styles['Heading2'].fontSize=16;styles['Heading2'].leading=21;styles['Heading2'].spaceBefore=15;styles['Heading2'].spaceAfter=9
styles['Heading3'].fontSize=11.5;styles['Heading3'].leading=16;styles['Heading3'].spaceBefore=9;styles['Heading3'].spaceAfter=6
styles.add(ParagraphStyle('Cell',fontName='KevinArial',fontSize=9.1,leading=12.6,spaceAfter=0))
styles.add(ParagraphStyle('Small',parent=styles['BodyText'],fontSize=9,leading=12.5,textColor=colors.HexColor('#435966')))
styles.add(ParagraphStyle('Ledger',parent=styles['Small'],leading=11.3,spaceBefore=0,spaceAfter=4))

def paragraph(text,style='BodyText'):
    return Paragraph(E(text).replace('\n','<br/>'),styles[style])

class LearningPDF:
    def __init__(self,path,subject):self.path=path;self.subject=subject;self.story=[]
    def p(self,text,style='BodyText'):self.story.append(paragraph(text,style))
    def heading(self,text,level=2):
        self.story.append(CondPageBreak(95 if level==2 else 65));self.p(text,'Heading'+str(level))
    def table(self,rows,widths=None):
        header=['Category / case','Meaning / distinction','Condition / recognition clue']
        data=[[paragraph(t,'Cell') for t in r] for r in [header]+rows]
        t=Table(data,colWidths=widths or [112,187,200],repeatRows=1,hAlign='LEFT')
        t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#dcebea')),('VALIGN',(0,0),(-1,-1),'TOP'),('GRID',(0,0),(-1,-1),.4,colors.HexColor('#bdcecf')),('LEFTPADDING',(0,0),(-1,-1),7),('RIGHTPADDING',(0,0),(-1,-1),7),('TOPPADDING',(0,0),(-1,-1),7),('BOTTOMPADDING',(0,0),(-1,-1),7),('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,colors.HexColor('#f5f8f8')])]))
        self.story.extend([t,Spacer(1,9)])
    def summary(self,n):
        for x in [n]+n['extra']:
            self.heading(x['title'],3);self.p('Classification basis: '+x['basis']);self.p('Scope and boundaries: '+x['scope'],'Small');self.table(x['rows'])
        for title,key in [('Why the categories fit together','reason'),('Recognize and select the model','decision'),('Common confusion / limit','boundary')]:
            self.heading(title,3);self.p(n[key])
    def save(self):
        outlines=[]
        class BookDoc(SimpleDocTemplate):
            def afterFlowable(doc,flowable):
                if isinstance(flowable,Paragraph) and flowable.style.name in ('Heading1','Heading2'):
                    outlines.append([1 if flowable.style.name=='Heading1' else 2,flowable.getPlainText(),doc.page])
        def page(canvas,doc):
            canvas.saveState();canvas.setFont('KevinArial',8);canvas.setFillColor(colors.HexColor('#4a6269'))
            canvas.drawString(48,24,f'Kevin / {self.subject} / Summary-first edition v4');canvas.drawRightString(547,24,str(doc.page));canvas.restoreState()
        BookDoc(str(self.path),pagesize=(595.28,841.89),leftMargin=48,rightMargin=48,topMargin=43,bottomMargin=44,title=f'Kevin - {self.subject} - Summary-first learning guide',author='Kevin personal study resources').build(self.story,onFirstPage=page,onLaterPages=page)
        doc=pymupdf.open(self.path);doc.set_toc(outlines);doc.saveIncr();doc.close()

def coverage(root,subject,concepts,old):
    rows=[]
    if subject=='Physics':
        paths={'1':'928 AM/chap 1 WM.pdf','2':'929 AM/chap 2 WM.pdf','3':'930 AM/chap 3 WM.pdf','4':'932 AM/chap 4.pdf','5':'932 AM (1)/chap 5 WM.pdf','6':'932 AM (1)/Chap 6 WM.pdf','7':'933 AM/Chap 7 WM.pdf','8':'933 AM/Chap 8.pdf'}
        sm=old['section_map']
        for ch,path in paths.items():
            doc=pymupdf.open(root/'sources'/path);found={}
            for page in doc:
                for m in re.finditer(r'\b(\d+\.\d+)\s+Summary Notes\s*([^\n]*)',page.get_text()):
                    found.setdefault(m[1],(page.number+1,m[2].strip()))
            assert found,(ch,path)
            for sec,(page,title) in found.items():
                ids=[c['id'] for c in concepts if c['id'].startswith(ch+'.') and sec in sm.get(c['id'],[c['id']])]
                assert ids,(sec,path)
                rows.append([path,sec+' '+title,str(page),', '.join(ids),'Main workbook summary section; completed classification and explanation supplied'])
        for c in concepts:
            if c['id'].startswith('9.'):
                rows.append(['Supplied 2025 IB question set','IB bridge: '+c['title'],'See question index',c['id'],'Additional teaching bridge; not an extra school-workbook chapter'])
    else:
        groups={}
        for cid,(name,page) in old['refs'].items():groups.setdefault(name,[]).append(cid)
        groups['Electro 4 Different applications of cells.pdf']=['3.1','3.3','3.4','3.6']
        groups['2026_Organic_Chemistry_Workbook_Refreshed.docx']=[c['id'] for c in concepts if c['id'].startswith('6.')]
        groups['2019 Thermochem workbook.pdf']=[c['id'] for c in concepts if c['id'].startswith('1.')]
        groups['Organic Chemistry Reactions Summary sheet.pdf']=['6.4','6.7','6.8','6.9']
        for name,prefixes in {'Ch11_Chem thermo.pdf':['1.1','1.2','1.3','1.4','1.8'],'Ch12_Chem thermo.pdf':['1.5','1.6','1.7'],'Ch13_Chem.pdf':['2.'],'Ch14_Chem.pdf':['3.'],'Ch15_Equilibrium.pdf':['4.'],'Ch16_Acid-Base Eq.pdf':['5.']}.items():
            groups[name]=[c['id'] for c in concepts if any(c['id'].startswith(p) for p in prefixes)]
        for name,ids in groups.items():
            path=root/'sources'/name
            assert path.exists(),name
            extent=f'1-{len(pymupdf.open(path))}' if path.suffix.lower()=='.pdf' else 'Original Word drawings / exercises'
            rows.append([name,'Written lesson / prerequisite / workbook',extent,', '.join(ids),'Topic coverage mapped; original examples and structural drawings remain available'])
    out=root/'output'/'Knowledge_Coverage_v4.csv'
    with out.open('w',newline='',encoding='utf-8-sig') as f:
        w=csv.writer(f);w.writerow(['Original source','Source section / role','Physical PDF pages','Guide concepts','Coverage and boundary']);w.writerows(rows)
    return rows

def build(subject):
    root=Path('C:/IB'+subject+'30') if subject=='Physics' else Path('C:/Chemistry30')
    out=root/'output';data=runpy.run_path(str(root/'tools/content.py'));notes=runpy.run_path(str(root/'tools/structured_notes.py'))['notes']
    concepts=data['concepts'];chapters=data['chapters'];assert set(notes)=={c['id'] for c in concepts}
    from diagrams_v4 import diagrams as added_diagrams
    diagrams={cid:[(drawing,caption)] for (kind,cid),(drawing,caption) in teaching_diagrams().items() if kind==subject}
    for (kind,cid),figures in added_diagrams().items():
        if kind==subject:diagrams.setdefault(cid,[]).extend(figures)
    illustration_rows=[]
    for cid,figures in diagrams.items():
        for number,(drawing,caption) in enumerate(figures,1):
            filename=f'Concept_{cid}_v4_{number}.svg';svg_path=out/filename;renderSVG.drawToFile(drawing,str(svg_path))
            svg=svg_path.read_text(encoding='utf8').replace('font-family: KevinArial;','font-family: Arial, sans-serif;')
            svg=re.sub(r'<!DOCTYPE svg[\s\S]*?>\s*','',svg).replace('<title>...</title>',f'<title>{subject} concept {cid}, figure {number}</title>').replace('<desc>...</desc>','<desc>'+E(caption)+'</desc>')
            svg_path.write_text(svg,encoding='utf8');illustration_rows.append([cid,filename,caption])
    with (out/'Illustration_Index_v4.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f);w.writerow(['Concept','Figure file','Reading explanation']);w.writerows(illustration_rows)
    old=literals(root/'tools/build.py')
    if subject=='Chemistry':
        old['habits'][0]=('A practical memory routine','First read the completed course framework and chapter comparisons supplied in this edition. After understanding a summary, cover it and reconstruct the distinctions on a blank page. Explain the cause-and-effect chain aloud, solve with the worked example hidden, and later mix topics to practise selecting the model. Revisit an error after a day and again after about a week; these are suggested intervals, not a fixed exam schedule.')
    oldfile=out/f'Kevin_{subject}_Study_Pack.html'
    legacy=out/f'Kevin_{subject}_Study_Pack_before_v3.html'
    if not legacy.exists():legacy.write_bytes(oldfile.read_bytes())
    tree=LH.fromstring(legacy.read_text(encoding='utf8'))
    tree.xpath('//style')[0].text=(tree.xpath('//style')[0].text or '')+CSS
    tree.xpath('//title')[0].text=f'Kevin / {subject} / Summary-first learning guide v4'
    # Keep all source questions, diagrams, source flags and answer toggles intact.
    for c in concepts:
        card=tree.get_element_by_id('c'+c['id']);h3=card.find('h3');position=card.index(h3)+1
        for elem in LH.fragments_fromstring(summary_html(notes[c['id']])):
            card.insert(position,elem);position+=1
        if c['id'] in diagrams:
            for number,(drawing,caption) in enumerate(diagrams[c['id']],1):
                card.insert(position,LH.fragment_fromstring(f'<figure class="teaching-figure"><img src="Concept_{c["id"]}_v4_{number}.svg" alt="{E(caption)}"><figcaption><strong>Read the picture:</strong> {E(caption)} <a target="_blank" href="Concept_{c["id"]}_v4_{number}.svg">Open larger diagram</a></figcaption></figure>'));position+=1
    route=PHYSICS_ROUTE if subject=='Physics' else CHEM_ROUTE
    intro=f'''<section class="v4start" id="v4-start"><p class="eyebrow">Summary-first edition v4 / English / Long-term revision</p><h1>See the whole system.<br/>Then understand each part.</h1><p>This edition gives you the completed knowledge summaries first. You do not need to invent the categories yourself. Each comparison states its classification basis, its limits and the clues that select a model. Read the explanation of why it works, connect it to a familiar situation, and only then practise.</p><p><strong>Reading sequence:</strong> course overview below → completed chapter framework → completed concept comparison → why / model selection → principle and example → independent check → linked original questions. After you understand the supplied summary, cover it and reconstruct it to strengthen recall.</p><p><strong>Several classifications can coexist:</strong> a phenomenon can belong to different categories on different axes. An example list is not automatically an exhaustive taxonomy. Conditions and exceptions are part of the knowledge, not optional fine print.</p><p><a href="Kevin_{subject}_Study_Guide_v4.pdf">Print the full v4 teaching guide (PDF)</a> · <a href="Knowledge_Coverage_v4.csv">Written-source coverage ledger</a> · <a href="Kevin_{subject}_Study_Pack_v3.html">Preserved earlier edition</a></p>'''+('<p><a href="#c9.1">See the heat-transfer example: three mechanisms, phase change and simultaneous pathways</a></p>' if subject=='Physics' else '')+table_html(dict(title='The course in one connected framework',basis='What question are you trying to answer?',scope='A model-selection overview; use the detailed comparisons for conditions and exceptions.',rows=route))+'</section>'
    main=tree.xpath('//main')[0]
    # Remove the old front matter that asked Kevin to construct a map before seeing a completed summary.
    if subject=='Physics':
        for child in list(main):
            if child.tag=='section' and child.get('id')=='chapter1':break
            if child.tag not in ('label','input','p') or child.get('id')!='result':
                if child.tag in ('header','section'):main.remove(child)
    else:
        for key in ('system',):
            matches=tree.xpath(f'//*[@id="{key}"]')
            for elem in matches:elem.getparent().remove(elem)
        for elem in main.xpath('./header'):main.remove(elem)
        # Old concluding recall prompts are useful only after the supplied summaries.
        for module in tree.xpath('//section[contains(@class,"module")]'):
            for elem in module.xpath('./div[contains(@class,"framework")]'):
                if elem.find('h3') is not None:module.remove(elem)
    main.insert(0,LH.fragment_fromstring(intro))
    main[0].insert(2,LH.fragment_fromstring('<p><strong>Illustrated edition:</strong> '+str(len(illustration_rows))+' explanatory figures connect the summaries to particle behaviour, directions, processes and structures. Figures are schematic unless their axes or labels give a numerical model. Read the explanation below each picture before using it to solve a problem.</p>'))
    gallery='<section id="visual-locator"><h2>Find an illustrated concept</h2><p>'+ ' · '.join(f'<a href="#c{c["id"]}">{c["id"]} {E(c["title"])}</a>' for c in concepts if c['id'] in diagrams)+'</p></section>'
    main.insert(1,LH.fragment_fromstring(gallery))
    scope=('The school sequence contains eight workbook chapters; Chapter 9 adds models needed by this supplied IB set. The 99 IB main questions are from the 2025 session in three timezone versions, not three separate years. All 99 retain teaching routes and original marking references.' if subject=='Physics' else 'The school course is organized here into six teaching modules plus Chem 20 foundations. The five core compilations contain 560 indexed entries; 67 selected questions have expanded walkthroughs. Other entries retain an original-page view, a starting model and the supplied key. They are not presented as 560 independently solved and verified questions. Extra review pages can overlap with those compilations.')
    main[0].insert(3,LH.fragment_fromstring('<p class="scope">'+E(scope)+'</p>'))
    if subject=='Chemistry':
        habits=tree.xpath('//*[@id="habits"]')
        if habits:
            heading=habits[0].xpath('./h3')[0];heading.getnext().text=old['habits'][0][1]
    for n,title,desc in chapters:
        section=tree.get_element_by_id('chapter'+n)
        cs=[c for c in concepts if c['id'].startswith(n+'.')]
        block=f'<div class="chapter-map"><h3>Completed chapter framework</h3><p>{E(CHAPTER_LINKS[subject][n])}</p><ol>'+''.join(f'<li><a href="#c{c["id"]}">{c["id"]}: {E(notes[c["id"]]["title"])}</a> — {E(notes[c["id"]]["basis"])}</li>' for c in cs)+'</ol><p>Use these completed distinctions as your starting framework. The detailed tables below give the categories, comparisons and conditions; the examples then test those same distinctions.</p></div>'
        section.insert(1,LH.fragment_fromstring(block))
    ledger=coverage(root,subject,concepts,old)
    coverage_html='<section id="coverage-v4"><h2>Coverage, source boundaries and corrections</h2><p>Every main physics-workbook Summary Notes section / every mapped chemistry written lesson is cross-referenced in the coverage ledger. This is topic coverage, not a claim that every original exercise has a newly verified solution. The summaries distinguish school-model assumptions from general laws. Original sources and earlier editions are retained.</p><p><a href="Knowledge_Coverage_v4.csv">Open the detailed written-source ledger</a>. Original files remain in the source library below. Chemistry classroom videos are linked but have not been transcribed or reviewed minute by minute. Original chemical drawings and shared exam diagrams should be read from the supplied pages.</p><p>The revised summaries clarify overlapping classifications, heat-transfer mechanisms versus evaporation, constant-pressure versus constant-volume calorimetry, fixed-volume versus fixed-pressure inert-gas changes, salt dissolution versus hydrolysis, titration stages and polymer versus lipid structures where relevant. Source-key conflicts remain explicitly marked with their questions.</p></section>'
    # Subject-specific wording avoids implying the other course's sources were part of this folder.
    coverage_html=coverage_html.replace('Every main physics-workbook Summary Notes section / every mapped chemistry written lesson', 'Every main workbook Summary Notes section' if subject=='Physics' else 'Every mapped main written lesson')
    if subject=='Physics':
        coverage_html=coverage_html.replace('Chemistry classroom videos are linked but have not been transcribed or reviewed minute by minute. Original chemical drawings and shared exam diagrams should be read from the supplied pages.','Shared exam diagrams should be read from the supplied pages, with the axes and geometry intact.')
        coverage_html=coverage_html.replace('The revised summaries clarify overlapping classifications, heat-transfer mechanisms versus evaporation, constant-pressure versus constant-volume calorimetry, fixed-volume versus fixed-pressure inert-gas changes, salt dissolution versus hydrolysis, titration stages and polymer versus lipid structures where relevant.','The revised summaries clarify overlapping classifications, heat-transfer mechanisms versus evaporation, series versus parallel energy paths, momentum versus kinetic-energy conservation, alternative light models, detector evidence and particle bookkeeping.')
    main.append(LH.fragment_fromstring(coverage_html))
    nav=tree.xpath('//nav')
    if nav:
        for a in nav[0].xpath('.//a[@href="#system" or @href="#start"]'):a.set('href','#v4-start')
        nav[0].insert(0,LH.fragment_fromstring('<a href="#v4-start">New: completed summaries first</a>'))
        nav[0].insert(1,LH.fragment_fromstring('<a href="#visual-locator">Find an illustrated concept</a>'))
    # Cross-edition links to this pack resolve directly into the new edition.
    for elem in tree.xpath('//*[@href]'):
        val=elem.get('href')
        if val and val.startswith(f'Kevin_{subject}_Study_Pack.html#'):elem.set('href',val.replace('_Study_Pack.html#','_Study_Pack_v4.html#'))
        if subject=='Chemistry' and val and val.startswith('Chemistry_Question_Bank.html'):
            elem.set('href',val.replace('Chemistry_Question_Bank.html','Chemistry_Question_Bank_v4.html'))
    if subject=='Chemistry':
        banktext=(out/'Chemistry_Question_Bank.html').read_text(encoding='utf8').replace('Kevin_Chemistry_Study_Pack.html','Kevin_Chemistry_Study_Pack_v4.html')
        (out/'Chemistry_Question_Bank_v4.html').write_text(banktext,encoding='utf8')
    dest=out/f'Kevin_{subject}_Study_Pack_v4.html'
    dest.write_text('<!doctype html>\n'+LH.tostring(tree,encoding='unicode',method='html'),encoding='utf8')

    pdf=LearningPDF(out/f'Kevin_{subject}_Study_Guide_v4.pdf',subject)
    pdf.p('Kevin / '+subject,'Title');pdf.p('Illustrated, summary-first learning guide','Heading1')
    pdf.p('Completed classifications, connected explanations and practice\nEnglish edition v4 | 11 December 2026')
    pdf.p('Start with the supplied framework. Each concept gives you the categories and their boundaries before the detailed principle and questions. Understanding comes before recall: later, cover the completed summary and reconstruct it.')
    pdf.p('Use the matching v4 HTML for original question wording, diagrams, local source links, answer toggles and searchable topic cards. Keep output/ beside sources/. The printed guide includes teaching routes, not reproductions of every original question page.')
    pdf.p(scope,'Small')
    pdf.p(str(len(illustration_rows))+' explanatory figures are placed beside the concepts they explain. Read the caption for what to notice, how the picture connects to the principle, and which conditions limit the model. Pictures are schematic unless numerical labels state otherwise.','Small')
    pdf.heading('The course in one connected framework',2);pdf.table(route)
    pdf.heading('How to move from understanding to solving',2)
    pdf.p('1. Read the completed comparison and its classification basis. 2. Explain why the cases differ. 3. Use the recognition clues to select a model and state its assumptions. 4. Work the supplied example with the final result covered. 5. Try the independent check. 6. Open the linked source question, attempt it, then compare the route and original key. 7. Return later to a mixed-topic problem and reconstruct the summary from memory.')
    pdf.p('A classification is only complete within its stated scope. One real situation may involve several mechanisms at once. Never turn a list of common examples into a universal rule.')
    pdf.heading('Chapter locator',2)
    for n,title,_ in chapters:pdf.p(n+'. '+title+' — '+CHAPTER_LINKS[subject][n])
    if subject=='Physics':
        with (out/'IB_Question_Index.csv').open(encoding='utf-8-sig') as f:bank=list(csv.DictReader(f))
    else:
        with (out/'Question_Index.csv').open(encoding='utf-8-sig') as f:bank=list(csv.DictReader(f))
    question_count=0
    for n,title,desc in chapters:
        pdf.story.append(PageBreak());pdf.heading(n+'. '+title,1);pdf.p(desc);pdf.p('Completed chapter framework: '+CHAPTER_LINKS[subject][n])
        cs=[c for c in concepts if c['id'].startswith(n+'.')]
        for c in cs:pdf.p(c['id']+' '+notes[c['id']]['title']+' — '+notes[c['id']]['basis'],'Small')
        for c in cs:
            cid=c['id'];pdf.heading(cid+' '+c['title'],2)
            card=tree.get_element_by_id('c'+cid)
            for r in card.xpath('./p[contains(@class,"meta")]'):
                if 'source:' in r.text_content().lower() or 'lesson reference:' in r.text_content().lower():pdf.p(r.text_content(),'Small')
            pdf.p('Completed summary — read before the examples','Small');pdf.summary(notes[cid])
            if cid in diagrams:
                for drawing,caption in diagrams[cid]:pdf.story.append(KeepTogether([drawing,paragraph('Read the picture: '+caption,'Small'),Spacer(1,8)]))
            pdf.heading('The principle in plain language',3);pdf.p(c['explain'])
            pdf.heading('Equations / rules and their conditions',3);pdf.p(c.get('formula',c.get('rule','')))
            pdf.heading('In everyday life',3);pdf.p(c['life'])
            if subject=='Chemistry':
                connected=[q for q in bank if cid in q['Connections'].split(', ')]
                if connected:pdf.p('Connected source practice: '+', '.join(q['ID'] for q in connected)+'. All original pages and keys are attached in the offline HTML question bank.','Small')
            pdf.heading('Worked example',3);pdf.p(c['example'])
            pdf.heading('Independent check',3);pdf.p(c['practice']);pdf.p('Try it first; the answer appears in the end section.','Small')
            pdf.heading('Reusable question pattern',3);pdf.p(c['pattern'])
            if subject=='Physics':
                qs=[q for q in bank if cid in q['Concepts'].split(', ')]
                for q in qs:
                    pdf.heading(q['ID']+' / '+q['Topic'],3)
                    pdf.p('Original question PDF p'+q['Physical PDF pages']+'; marking PDF p'+q['Markscheme PDF pages']+'. Open the original pages in the HTML.','Small')
                    if q['Concepts'].split(', ')[0]==cid:
                        pdf.p(q['Teaching route']);question_count+=1
                        if q['Official MC letter']:pdf.p('Official multiple-choice answer: '+q['Official MC letter'],'Small')
                    else:pdf.p('Related model: '+cid+'. Full teaching route is under '+q['Concepts'].split(', ')[0]+'. Use the original diagram and identify how this concept supplies part of the solution.','Small')
            else:
                qs=[q for q in bank if cid in q['Connections'].split(', ')]
                for q in qs:
                    if q['Expanded walkthrough'] and q['Concept']==cid:
                        pdf.heading(q['ID']+' / '+q['Focus'],3);pdf.p('Original compilation: '+q['Original file']+'; physical PDF p'+q['Physical PDF pages']+'.','Small')
                        pdf.p(q['Expanded walkthrough']);question_count+=1
                        if q['Source issue']:pdf.p('SOURCE ISSUE: '+q['Source issue'])
                        pdf.p('Supplied key: '+q['Supplied key']+'; original key PDF p'+q['Key physical PDF page']+'.','Small')
    pdf.story.append(PageBreak());pdf.heading('Independent-check answers',1)
    for c in concepts:pdf.heading(c['id']+' '+c['title'],3);pdf.p(c['answer'])
    pdf.story.append(PageBreak());pdf.heading('Experimental reasoning and source limits',1)
    for key in ('labs','habits','notes'):
        for t,b in old.get(key,[]):pdf.heading(t,3);pdf.p(b)
    pdf.heading('Coverage ledger',2)
    pdf.p('Knowledge_Coverage_v4.csv maps '+str(len(ledger))+' written-source sections/resources to the new guide. Source_Inventory.csv retains the complete original inventory. The guide does not claim a fresh independent solution to every workbook, textbook or compilation item. Chemistry videos remain linked and untranscribed.')
    for row in ledger:pdf.p(row[0]+' | '+row[1]+' | PDF '+row[2]+' | guide '+row[3],'Ledger')
    pdf.save()
    # Preserve old files and make the existing entrance clearly point to v4.
    original=LH.fromstring(legacy.read_text(encoding='utf8'))
    banner=LH.fragment_fromstring(f'<section style="background:#e1f2ed;border:3px solid #1a7563;padding:24px;margin:25px"><h2>New v4: completed summaries first</h2><p><a href="Kevin_{subject}_Study_Pack_v4.html">Open the revised English learning guide</a> · <a href="Kevin_{subject}_Study_Guide_v4.pdf">Print the full v4 PDF</a></p><p>The earlier edition below is retained for reference.</p></section>')
    original.xpath('//main')[0].insert(0,banner)
    oldfile.write_text('<!doctype html>\n'+LH.tostring(original,encoding='unicode',method='html'),encoding='utf8')
    (out/'README_v4.txt').write_text(f'START HERE: Kevin_{subject}_Study_Pack_v4.html\nPRINT: Kevin_{subject}_Study_Guide_v4.pdf\nCompleted classifications come before explanations, examples and original questions.\nKeep output beside sources for offline original-file links.\nKnowledge_Coverage_v4.csv maps written sources to guide concepts.\nEarlier editions and all original sources are retained.\nNot every source exercise has a newly verified full solution.\n',encoding='utf8')
    if not (out/'README_before_v4.txt').exists():(out/'README_before_v4.txt').write_bytes((out/'README.txt').read_bytes())
    (out/'README.txt').write_bytes((out/'README_v4.txt').read_bytes())
    report=dict(subject=subject,concepts=len(concepts),illustrated_concepts=len(diagrams),figures=len(illustration_rows),completed_tables=sum(1+len(v['extra']) for v in notes.values()),classification_rows=sum(len(t['rows']) for v in notes.values() for t in [v]+v['extra']),coverage_rows=len(ledger),full_question_routes=question_count,pdf_pages=len(pymupdf.open(pdf.path)))
    (out/'Build_v4.json').write_text(json.dumps(report,indent=2),encoding='utf8');print(json.dumps(report))

if __name__=='__main__':
    for subject in ['Physics','Chemistry']:build(subject)
