"""Draw original Data glyphs on a 16-unit grid."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont

root=Path(__file__).resolve().parents[1]
folder=root/'stylesheets/PDA-Expand'
names='folder folder-open script config xml image sound mesh library application archive document'.split()
labels=['Folder','Open folder','Script','Config','XML','Image','Sound','Mesh / motion','Library','Application','Archive','Other file']
sheet=Image.new('RGB',(660,192),'#1e1e20')
pen=ImageDraw.Draw(sheet)
for i,name in enumerate(names):
    im=Image.new('RGBA',(128,128))
    d=ImageDraw.Draw(im)
    ink='#cdceca'
    def line(*a,w=11):
        d.line([round(x*8) for x in a],ink,w,joint='curve')
    def box(x,y,r,b):
        d.rectangle((8*x,8*y,8*r,8*b),outline=ink,width=11)
    if i==0:
        line(1.5,13,1.5,3,6,3,8,5,14.5,5,14.5,13,1,13)
        line(2,7,14,7,w=9)
    elif i==1:
        line(1.5,13,1.5,3,6,3,8,5,13,5,13,7)
        line(1.5,13,4,7,15,7,12.5,13,1,13)
    elif i==2:
        line(5,4,1,8,5,12); line(11,4,15,8,11,12);line(9,2,7,14)
    elif i==3:
        for x,y in [(5,3),(11,8),(7,13)]:
            line(1,y,15,y,w=9);line(x,y-2,x,y+2,w=23)
    elif i==4:
        line(2,14,2,1,10,1,14,5,14,14,1.5,14)
        line(6.5,6,4.5,8.5,6.5,11);line(9.5,6,11.5,8.5,9.5,11)
    elif i==5:
        box(1,2,15,14);line(2,12,6,8,9,11,11,9,14,12)
        d.ellipse((74,34,94,54),fill=ink)
    elif i==6:
        d.polygon([(8,48),(32,48),(64,16),(64,112),(32,80),(8,80)],ink)
        for r in [32,56]:d.arc((60-r,64-r,60+r,64+r),-49,49,ink,11)
    elif i==7:
        line(8,1,14,4.5,14,11.5,8,15,2,11.5,2,4.5,8,1)
        line(2,4.5,8,8,14,4.5);line(8,8,8,15)
    elif i==8:
        box(3,3,13,13);box(6,6,10,10)
        for x in [5,8,11]:
            line(x,1,x,3);line(x,13,x,15);line(1,x,3,x);line(13,x,15,x)
    elif i==9:
        box(1,2,15,14);line(4,5,7,8,4,11);line(8,11,12,11)
    elif i==10:
        box(2,1,14,15)
        for y in [2,4,6,8]:
            x=6 if y%4 else 8
            line(x,y,x+2,y,w=12)
        box(6,10,10,13)
    else:
        line(3,15,3,1,9,1,13,5,13,15,2.5,15)
        line(9,1,9,5,13,5)
    im=im.resize((64,64),Image.Resampling.LANCZOS)
    im.save(folder/(name+'.png'))
    x,y=(i%3)*220,(i//3)*48
    for a,b in [(14,26),(60,16)]:
        t=im.resize((b,b),Image.Resampling.LANCZOS)
        sheet.paste(t,(x+a,y+24-b//2),t)
    pen.text((x+92,y+24),labels[i],font=ImageFont.truetype('segoeui.ttf',15),fill=ink,anchor='lm')
sheet.save(root/'docs/previews/data-icons.png')
