from pathlib import Path
import os,json,glob,re
from PIL import Image
from playwright.sync_api import sync_playwright
from lxml import html
from urllib.parse import unquote,urlsplit
import pymupdf as pdf
tmp=Path(os.environ['TEMP'])
root=Path(__file__).resolve().parent.parent
out=root/'output'
pack=next(out.glob('*v5.html'))
review=out/'final_review/index.html'
animations=root/'animations/index.html'
lessons=json.loads(animations.read_text(encoding='utf8').split('const lessons=')[1].split(';</script>')[0])
lesson_ids=[l['id'] for l in lessons]
assert len(set(lesson_ids))==45
ids={animations:set(lesson_ids)|set(html.parse(str(animations)).xpath('//@id'))}
for lesson in lessons:
 if lesson['mode']!='2':assert (animations.parent/'media'/(lesson['id']+'.mp4')).is_file()
cards=html.parse(str(pack)).xpath('//article[@class="concept"]')
assert [c.get('id') for c in cards]==['c'+k for k in lesson_ids]
for c,k in zip(cards,lesson_ids):
 assert c.xpath('./a[@class="online watch"]/@href')==['../animations/index.html#'+k]
links=0
for file in [root/'START_HERE.html',pack,review]:
 doc=html.parse(str(file))
 for val in doc.xpath('//@href|//@src'):
  u=urlsplit(val)
  if u.scheme:continue
  path=(file.parent/unquote(u.path)).resolve() if u.path else file
  assert path.exists(),val
  if u.fragment and path.suffix=='.html':
   if path not in ids:ids[path]=set(html.parse(str(path)).xpath('//@id'))
   assert unquote(u.fragment) in ids[path],val
  links+=1
def questions(file):return [(i.get('id'),' '.join(i.text_content().split())) for i in html.parse(str(file)).xpath('//div[@class="question"]')]
qs=questions(pack)
assert qs==questions(next(out.glob('*v4.html')))
errors=[]
with sync_playwright() as p:
 browser=p.chromium.launch(channel='chrome')
 page=browser.new_page()
 page.on('pageerror',lambda e:errors.append(str(e)))
 page.goto((root/'START_HERE.html').as_uri())
 page.locator('a[href$="Pack_v5.html"]').click()
 page.add_style_tag(content='html{scroll-behavior:auto!important}')
 page.locator('nav a[href="#experiments"]').click()
 page.locator('#experiments a').nth(2).click()
 print('labs',page.locator('.lab5 output').all_text_contents())
 assert page.locator('.lab5 svg').count()==7
 assert page.evaluate('[...document.querySelectorAll(".read5 img")].every(i=>i.naturalWidth>0)')
 for width in [1280,390]:
  page.set_viewport_size({'width':width,'height':850})
  print(width,page.evaluate('document.documentElement.scrollWidth'))
  page.locator('[data-lab="4.3"]').screenshot(path=tmp/f'phcheck{width}.png')
  if width==390:
   print(page.evaluate('[...document.querySelectorAll("*")].filter(e=>e.getBoundingClientRect().right>395&& !e.closest(".scroll")).slice(0,6).map(e=>e.outerHTML.slice(0,74))'))
 page.locator('#search').fill('Velocity selector')
 assert page.locator('[id="c4.3"]').is_visible()
 page.locator('#search').fill('')
 page.locator('.read5 summary').first.click()
 assert page.locator('.read5 details').first.get_attribute('open')!=None
 for lab in page.locator('.lab5').all():
  key=lab.get_attribute('data-lab')
  default=lab.locator('output').inner_text()
  for slider in lab.locator('input').all():
   for op in ['Home','End']:
    slider.press(op)
    assert lab.evaluate("e=>!/(NaN|Infinity)/.test(e.innerHTML)")
   lab.locator('button').click()
   assert default==lab.locator('output').inner_text()
  if key=='5.3':
   lab.locator('input').fill('10')
   assert 'Parallel' in lab.locator('output').inner_text()
  if key=='4.3':
   lab.locator('input').first.fill('200')
   assert 'down' in lab.locator('output').inner_text()
  if key=='4.5':
   lab.locator('input').fill('60')
   assert 'Counterclockwise' in lab.locator('output').inner_text()
   page.wait_for_timeout(520)
   assert 'Steady' in lab.locator('output').inner_text()
 page.goto(review.as_uri())
 print('review width',page.evaluate('document.documentElement.scrollWidth'))
 page.locator('#set-a summary').first.click()
 page.locator('a[href="#retry-NR5"]').click()
 page.locator('#retry-NR5 summary').click()
 assert '28.1' in page.locator('#retry-NR5').inner_text()
 assert page.locator('#same details').count()==10
 page.locator('#retry-NR5 a').first.click()
 assert page.url.endswith('v5.html#c5.2'),page.url
 assert not errors,errors
 for j in range(2):
  canvas=Image.new('RGB',(960,8*171),'white')
  for i,f in enumerate(sorted((out/'_assets/v5').glob('*.svg'))[16*j:16*j+16]):
   page.set_viewport_size(dict(width=720,height=252))
   page.goto(f.as_uri())
   import io
   canvas.paste(Image.open(io.BytesIO(page.screenshot())).resize((480,168)),(i%2*480,i//2*171))
  canvas.save(tmp/f'phcheckfig{j}.png')
 browser.close()
report={'local_links':links,'unchanged_question_placements':len(qs),'labs':7,'errors':errors}
for file in [next(out.glob('*v5.pdf')),next((out/'final_review').glob('*v5.pdf'))]:
 d=pdf.open(file)
 report[file.name]=len(d)
 if len(d)==25:
  assert all('3 Change' in d[i].get_text() for i in range(20))
  nums=[1,2,10,21]
 else:
  assert [link['uri'].split('#')[-1] for page in d for link in page.get_links() if '/animations/#' in link.get('uri','')]==lesson_ids
  print('short pages',[(p.number+1,len(p.get_text())) for p in d if len(p.get_text())<420])
  assert sum(p.get_text().count('Predict first') for p in d)==36
  nums=[1,3]+[p.number+1 for p in d if 'Beyond 2F' in p.get_text() or 'velocity graph, two' in p.get_text()]
 canvas=Image.new('RGB',(940,1334),'white')
 for j,n in enumerate(nums[:4]):
  pix=d[n-1].get_pixmap(matrix=pdf.Matrix(.78,.78))
  canvas.paste(Image.frombytes('RGB',(pix.width,pix.height),pix.samples),(j%2*470,j//2*667))
 canvas.save(tmp/f'phcheck{len(d)}.png')
print(report)
(root/'working/reports/Validation_v5.json').write_text(json.dumps(report,indent=2))



