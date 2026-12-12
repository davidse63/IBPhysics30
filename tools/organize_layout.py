"""Organize generated study packs; retain sources and allow --restore before rebuilding."""
from pathlib import Path
from urllib.parse import urlsplit, unquote, quote
import csv, hashlib, json, os, shutil, sys
from lxml import html

ROOTS=[Path('C:/IBPhysics30'),Path('C:/Chemistry30')]

def safe(path,root):
    path=path.resolve();root=root.resolve()
    if path==root or not path.is_relative_to(root):raise ValueError(f'Outside workspace: {path}')
    return path

def local_target(base,value):
    u=urlsplit(value)
    if u.scheme or u.netloc:return None
    return (base.parent/unquote(u.path)).resolve() if u.path else base.resolve()

def moved_url(value,old,new,mapping):
    u=urlsplit(value)
    if u.scheme or u.netloc or not u.path:return value
    target=local_target(old,value);target=mapping.get(target,target)
    relative=quote(os.path.relpath(target,new.parent).replace('\\','/'),safe='/')
    return relative+('?' + u.query if u.query else '')+('#'+u.fragment if u.fragment else '')

def rewrite(old,new,mapping):
    if old.suffix.lower()=='.html':
        doc=html.fromstring(old.read_text(encoding='utf8'))
        for el in doc.iter():
            for attr in ('href','src','poster'):
                value=el.get(attr)
                if value:el.set(attr,moved_url(value,old,new,mapping))
        old.write_text('<!doctype html>\n'+html.tostring(doc,encoding='unicode',method='html'),encoding='utf8')
    elif old.name=='Illustration_Index_v4.csv':
        with old.open(encoding='utf-8-sig',newline='') as f:rows=list(csv.reader(f))
        for row in rows[1:]:row[1]=moved_url(row[1],old,new,mapping)
        with old.open('w',encoding='utf-8-sig',newline='') as f:csv.writer(f).writerows(rows)

def source_signature(root):
    return {str(p.relative_to(root)):[p.stat().st_size,p.stat().st_mtime_ns] for p in (root/'sources').rglob('*') if p.is_file()}

def check(root):
    errors=[];count=0;idcache={}
    docs=list((root/'output').rglob('*.html'))+[root/'START_HERE.html']
    for path in docs:
        if not path.exists():continue
        doc=html.parse(str(path))
        for attr in ('href','src','poster'):
            for value in doc.xpath('//@'+attr):
                target=local_target(path,value)
                if target is None:continue
                count+=1
                if not target.exists():errors.append([str(path.relative_to(root)),value]);continue
                fragment=unquote(urlsplit(value).fragment)
                if fragment and target.suffix.lower()=='.html' and not fragment.startswith(('page=','concept=')):
                    if target not in idcache:idcache[target]=set(html.parse(str(target)).xpath('//@id'))
                    if fragment not in idcache[target]:errors.append([str(path.relative_to(root)),value,'missing fragment'])
    return {'links_checked':count,'errors':errors}

def organize(root):
    root=root.resolve();out=root/'output';subject='Physics' if 'Physics' in root.name else 'Chemistry'
    reportdir=root/'working/reports';reportdir.mkdir(parents=True,exist_ok=True)
    manifest=reportdir/'cleanup_manifest.json'
    if manifest.exists() and json.loads(manifest.read_text())['state']=='organized':
        print(json.dumps({'root':str(root),'already_organized':True,**check(root)}));return
    before=source_signature(root);plan={};pdfhash={}
    for p in sorted(out.rglob('*')):
        if not p.is_file():continue
        p=safe(p,root);name=p.name
        if p.relative_to(out).parts[0]=='final_review':continue
        if 'playwright' in p.relative_to(out).parts:continue
        if p.parent.name in ('exam_pages','question_pages'):dest=out/'_assets'/p.parent.name/name
        elif p.suffix=='.svg':dest=out/'_assets'/'figures'/name
        elif p.suffix=='.json' or name.endswith('_Notes.md'):dest=reportdir/name
        elif name in (f'Kevin_{subject}_Study_Pack_v4.html',f'Kevin_{subject}_Study_Guide_v4.pdf','Chemistry_Question_Bank_v4.html','README.txt'):dest=p
        elif p.suffix=='.csv' and '_v3' not in name:dest=out/'reference'/name
        elif 'Framework' in name or name in ('Chapter_Framework_Template.html',):dest=out/'reference'/name
        else:dest=out/'archive'/name
        dest=safe(dest,root)
        if dest!=p and dest.exists():raise FileExistsError(dest)
        plan[p]=dest
        if p.suffix=='.pdf':pdfhash[str(p)]=hashlib.file_digest(p.open('rb'),'sha256').hexdigest()
    for p in root.glob('*.zip'):plan[safe(p,root)]=safe(root/'original_downloads'/p.name,root)
    # Inspect every deletion target in this same workspace before recursive removal.
    delete_dirs=[root/'.playwright-cli',out/'playwright',root/'tools/__pycache__',root/'working/v3_review',root/'working/v4_review',root/'working/diagram_review_v4']
    deleted=[]
    for folder in delete_dirs:
        folder=safe(folder,root)
        if folder.exists():
            if folder.is_symlink():raise ValueError(folder)
            deleted.extend([{'path':str(f.relative_to(root)),'bytes':f.stat().st_size} for f in folder.rglob('*') if f.is_file()])
    loose=[safe(p,root) for p in (root/'working').iterdir() if p.is_file() and p.suffix.lower() in ('.png','.jpg','.jpeg')]
    deleted.extend([{'path':str(f.relative_to(root)),'bytes':f.stat().st_size} for f in loose])
    data={'state':'planned','moves':[[str(a),str(b)] for a,b in plan.items() if a!=b],'documents':[[str(a),str(b)] for a,b in plan.items() if a.suffix in ('.html','.csv')],'deleted_generated_files':deleted,'source_files':len(before)}
    manifest.write_text(json.dumps(data,indent=2),encoding='utf8')
    for a,b in plan.items():rewrite(a,b,plan)
    for a,b in plan.items():
        if a==b:continue
        b.parent.mkdir(parents=True,exist_ok=True);a.rename(b)
    for folder in delete_dirs:
        folder=safe(folder,root)
        if folder.exists():shutil.rmtree(folder)
    for p in loose:safe(p,root).unlink()
    for folder in sorted(out.rglob('*'),key=lambda p:len(p.parts),reverse=True):
        if folder.is_dir() and not any(folder.iterdir()):safe(folder,root).rmdir()
    assert source_signature(root)==before,'Source changed'
    for old,digest in pdfhash.items():
        target=plan[Path(old)];assert hashlib.file_digest(target.open('rb'),'sha256').hexdigest()==digest,target
    bank='<p><a href="output/Chemistry_Question_Bank_v4.html">Open the chemistry question bank</a></p>' if subject=='Chemistry' else ''
    review='<section class="final-review"><h2>January exam review</h2><p><a href="output/final_review/index.html">Start with the 30-minute diagnostic</a></p><p>Use the concept worksheet, fresh retest questions and Alberta digital practice.</p></section>' if (out/'final_review/index.html').is_file() else ''
    (root/'START_HERE.html').write_text(f'''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Kevin / {subject} / Start here</title><style>body{{font:18px/1.7 Arial,sans-serif;max-width:850px;margin:50px auto;padding:20px;color:#183d4c;background:#f2f7f6}}a{{color:#126b70}}section{{background:white;padding:25px;border-radius:10px;margin-bottom:1rem}}h1{{line-height:1.2}}</style><h1>Kevin / {subject}</h1>{review}<section><h2>Current illustrated learning guide</h2><p><a href="output/Kevin_{subject}_Study_Pack_v4.html">Open the English illustrated guide</a></p><p><a href="output/Kevin_{subject}_Study_Guide_v4.pdf">Open the printable PDF</a></p>{bank}<p>Use the diagrams, summaries and worked examples to review a topic after trying it.</p></section><h2>Other materials</h2><p><a href="output/reference/">Indexes, study templates and reference sheets</a> · <a href="sources/">Original teaching resources</a> · <a href="original_downloads/">Original download ZIPs</a> · <a href="output/archive/">Previous guide editions</a></p><p>Keep these folders together so local question and image links continue to work.</p></html>''',encoding='utf8')
    (out/'README.txt').write_text(f'CURRENT GUIDE: Kevin_{subject}_Study_Pack_v4.html\nPRINT: Kevin_{subject}_Study_Guide_v4.pdf\n_assets: supporting figures and original question-page images; keep these files.\nreference: question indexes, source/coverage ledgers and revision templates.\narchive: previous editions, retained for reference.\nStart from ../START_HERE.html. Keep output beside sources.\n',encoding='utf8')
    (root/'README.txt').write_text('Open START_HERE.html for the latest illustrated study guide and printable PDF.\n\noutput/ - current guide, with images, reference files and older editions in subfolders.\nsources/ - original extracted B2L resources, unchanged.\noriginal_downloads/ - original ZIP downloads.\ntools/ - generation and maintenance scripts.\nworking/ - extracted text, OCR results, question metadata and check reports.\n\nMaintenance: existing generators expect the earlier flat output layout. Before rebuilding, run:\npython tools/organize_layout.py --restore\nAfter rebuilding, run:\npython tools/organize_layout.py\nThe organizer processes both courses; deleted screenshots and caches can be regenerated.\n',encoding='utf8')
    result=check(root)
    data.update(state='organized',deleted_count=len(deleted),deleted_bytes=sum(x['bytes'] for x in deleted),moved_count=sum(a!=b for a,b in plan.items()),source_files_unchanged=True,pdf_bytes_unchanged=True,validation=result)
    manifest.write_text(json.dumps(data,indent=2),encoding='utf8')
    print(json.dumps({'root':str(root),'moved':data['moved_count'],'deleted_generated_files':data['deleted_count'],'reclaimed_MB':round(data['deleted_bytes']/1048576,1),**result}))

def restore(root):
    manifest=root/'working/reports/cleanup_manifest.json';data=json.loads(manifest.read_text(encoding='utf8'))
    if data['state']!='organized':return
    mapping={Path(new):Path(old) for old,new in data['moves']}
    for old,new in data['documents']:rewrite(safe(Path(new),root),safe(Path(old),root),mapping)
    for new,old in mapping.items():
        new=safe(new,root);old=safe(old,root)
        if old.exists():raise FileExistsError(old)
        old.parent.mkdir(parents=True,exist_ok=True);new.rename(old)
    data['state']='restored';manifest.write_text(json.dumps(data,indent=2),encoding='utf8');print('Restored flat layout: '+str(root))

if __name__=='__main__':
    for root in ROOTS:
        if '--check' in sys.argv:print(json.dumps({'root':str(root),**check(root)}))
        elif '--restore' in sys.argv:restore(root)
        else:organize(root)
