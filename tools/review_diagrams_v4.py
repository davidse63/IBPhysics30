from pathlib import Path
import json
from PIL import Image,ImageDraw
import pymupdf
from reportlab.graphics import renderPDF
from reportlab.graphics.shapes import String
from reportlab.pdfbase.pdfmetrics import stringWidth
import build_v4
from diagrams_v4 import diagrams

figures={key:[value] for key,value in build_v4.teaching_diagrams().items()}
for key,values in diagrams().items():figures.setdefault(key,[]).extend(values)
review=Path('C:/IBPhysics30/working/diagram_review_v4');review.mkdir(parents=True,exist_ok=True)
images=[];issues=[]
for (subject,cid),values in figures.items():
    for number,(drawing,caption) in enumerate(values,1):
        name=f'{subject}_{cid}_{number}';pdf=review/(name+'.pdf');renderPDF.drawToFile(drawing,str(pdf))
        doc=pymupdf.open(pdf);pix=doc[0].get_pixmap(matrix=pymupdf.Matrix(1.6,1.6));png=review/(name+'.png');pix.save(png)
        for item in drawing.contents:
            if isinstance(item,String):
                width=stringWidth(item.text,item.fontName,item.fontSize)
                if item.x<0 or item.x+width>499 or item.y<0 or item.y+item.fontSize>drawing.height:issues.append([name,item.text,item.x,item.y,width])
            else:
                bounds=item.getBounds()
                if bounds and (bounds[0]<-.1 or bounds[1]<-.1 or bounds[2]>499.1 or bounds[3]>drawing.height+.1):issues.append([name,type(item).__name__,bounds])
        images.append((name,png))
for start in range(0,len(images),8):
    canvas=Image.new('RGB',(1640,4*510),(220,228,231));pen=ImageDraw.Draw(canvas)
    for j,(name,png) in enumerate(images[start:start+8]):
        im=Image.open(png);im.thumbnail((800,470));x=(j%2)*820+10;y=(j//2)*510+28
        canvas.paste(im,(x,y));pen.text((x,y-20),name,fill='black')
    canvas.save(review/f'sheet_{start//8+1}.jpg')
(review/'issues.json').write_text(json.dumps(issues,indent=2));print(json.dumps({'figures':len(images),'bounds_issues':issues,'folder':str(review)}))
