from pathlib import Path
import pymupdf as f,subprocess,concurrent.futures,json
jobs=[]
for p in Path('sources').rglob('*.pdf'):
 if p.name.startswith('GLO') or p.name=='Selected Cutnell Pages.pdf':
  d=f.open(p)
  for i,page in enumerate(d):
   target=Path('working')/(p.stem+f'_{i+1}.png');page.get_pixmap(matrix=f.Matrix(1.8,1.8)).save(target);jobs.append((p,i,target))
def run(job):
 p,i,img=job
 r=subprocess.run(['C:/Program Files/Tesseract-OCR/tesseract.exe',str(img),'stdout','--psm','3'],capture_output=True)
 return str(p),i,r.stdout.decode('utf8',errors='replace')
result=list(concurrent.futures.ThreadPoolExecutor(max_workers=4).map(run,jobs))
Path('working/ocr.json').write_text(json.dumps(result,ensure_ascii=False),encoding='utf8')
for name in dict.fromkeys(x[0] for x in result):
 Path('working/text',Path(name).parent.name+'__'+Path(name).stem+'_OCR.txt').write_text('\n'.join(f'=== PDF PAGE {i+1} ===\n{t}' for n,i,t in result if n==name),encoding='utf8')
print('OCR pages',len(result))
