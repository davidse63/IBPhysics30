from pathlib import Path
from urllib.parse import unquote,urlsplit
from lxml import html
import csv,json,re
import pymupdf
from PIL import Image,ImageDraw

cache={}
def ids(path):
    if path not in cache:cache[path]=set(html.parse(str(path)).xpath('//@id'))
    return cache[path]

for subject,root in [('Physics',Path('C:/IBPhysics30')),('Chemistry',Path('C:/Chemistry30'))]:
    out=root/'output';name=f'Kevin_{subject}_Study_Pack_v4.html';path=out/name;tree=html.parse(str(path))
    failures=[];checked=0
    link_docs=[(path,tree)]
    if subject=='Chemistry':
        bankpath=out/'Chemistry_Question_Bank_v4.html';banktree=html.parse(str(bankpath));link_docs.append((bankpath,banktree))
        assert len(banktree.xpath('//article[contains(@class,"bankitem")]'))==560
        original_bank=html.parse(str(out/'Chemistry_Question_Bank.html'))
        revised={a.get('id'):a.text_content() for a in banktree.xpath('//article[contains(@class,"bankitem")]')}
        assert all(revised[a.get('id')]==a.text_content() for a in original_bank.xpath('//article[contains(@class,"bankitem")]'))
    for document,dom in link_docs:
      for attr in ('href','src'):
        for val in dom.xpath('//@'+attr):
            u=urlsplit(val)
            if u.scheme or u.netloc:continue
            target=(out/unquote(u.path)).resolve() if u.path else document
            checked+=1
            if not target.exists():failures.append(('missing',val));continue
            if u.fragment and target.suffix=='.html' and not u.fragment.startswith(('page=','concept=')):
                if unquote(u.fragment) not in ids(target):failures.append(('fragment',val))
    allids=tree.xpath('//@id');assert len(allids)==len(set(allids)),subject
    figures=tree.xpath('//figure[contains(@class,"teaching-figure")]')
    assert len(figures)==(23 if subject=='Physics' else 22)
    assert all(f.xpath('./img[@alt]') and f.xpath('./figcaption') for f in figures)
    legacy=html.parse(str(out/f'Kevin_{subject}_Study_Pack_before_v3.html'))
    for card in legacy.xpath('//article[contains(@class,"concept")]'):
        new=tree.xpath('//*[@id="'+card.get('id')+'"]')[0]
        # Existing source-question blocks and solutions are retained byte-for-byte in text.
        for node in card.xpath('.//div[contains(@class,"question")]|.//details'):
            if node.get('id'):
                matches=new.xpath('.//*[@id="'+node.get('id')+'"]')
                assert matches and matches[0].text_content()==node.text_content(),node.get('id')
        assert len(new.xpath('./section[contains(@class,"completed")]'))==1,card.get('id')
    doc=pymupdf.open(out/f'Kevin_{subject}_Study_Guide_v4.pdf');bounds=[];sparse=[];replacements=[]
    for page in doc:
        for w in page.get_text('words'):
            if w[0]<47 or w[2]>550 or w[1]<39 or w[3]>822:bounds.append((page.number+1,w[:5]))
        if len(page.get_text())<350:sparse.append((page.number+1,len(page.get_text())))
        if '\ufffd' in page.get_text():replacements.append(page.number+1)
    assert not failures,(subject,failures[:15])
    assert not bounds,(subject,bounds[:10])
    assert not replacements,(subject,replacements)
    assert sum(p.get_text().count('Read the picture:') for p in doc)==len(figures)
    review=root/'working/v4_review';review.mkdir(parents=True,exist_ok=True)
    # Contact sheets cover every output page; larger samples include every new diagram.
    for start in range(0,len(doc),30):
        sheet=Image.new('RGB',(1000,6*302),(221,228,231));draw=ImageDraw.Draw(sheet)
        for k in range(start,min(start+30,len(doc))):
            pix=doc[k].get_pixmap(matrix=pymupdf.Matrix(.31,.31));im=Image.frombytes('RGB',[pix.width,pix.height],pix.samples)
            x=(k-start)%5*200;y=(k-start)//5*302;sheet.paste(im,(x+7,y+19));draw.text((x+8,y+3),f'{subject} / {k+1}',fill='black')
        sheet.save(review/f'contact_{start+1:03}.jpg')
    sample={0,4,len(doc)-1}
    needles=['Heat transfer: three basic','Three heat-transfer mechanisms','Uncatalysed peak','Schematic titration curve','ONE CHOSEN PARTICLE','Four fundamental interactions','Initial: weak acid']
    for page in doc:
        if any(s in page.get_text() for s in needles):sample.add(page.number)
    for i in sorted(sample):doc[i].get_pixmap(matrix=pymupdf.Matrix(1.25,1.25)).save(review/f'page_{i+1:03}.png')
    report=dict(subject=subject,links_checked=checked,broken_links=failures,concepts=len(tree.xpath('//article[contains(@class,"concept")]')),figures=len(figures),pdf_pages=len(doc),pdf_bookmarks=len(doc.get_toc()),out_of_bounds_words=len(bounds),replacement_glyphs=replacements,sparse_pages=sparse,visual_review_folder=str(review))
    (out/'Validation_v4.json').write_text(json.dumps(report,indent=2),encoding='utf8');print(json.dumps(report))
