"""Build optional Zone QSS and supersampled 32-unit instrument glyphs."""
from pathlib import Path
from math import sin,cos,pi
from PIL import Image,ImageDraw
from toolbar import actions

root=Path(__file__).resolve().parents[1]/'stylesheets'
assets=root/'PDA-Expand'
S=8
def glyph(i,active):
    im=Image.new('RGBA',(32*S,32*S))
    d=ImageDraw.Draw(im)
    ink='#f5e790' if active else '#d0d0c4'
    y='#ffe976' if active else '#ddc462'
    def pts(args): return [round(v*S) for v in args]
    def line(*a,c=ink,w=1.9):
        d.line(pts(a),c,round(w*S),joint='curve')
    def polygon(*a,c=ink): d.polygon(pts(a),c)
    def ring(x,b,r,c=ink,w=1.8,solid=False):
        d.ellipse(pts((x-r,b-r,x+r,b+r)),c if solid else None,c,round(w*S))
    def arc(x,b,r,a,z,c=ink,w=2):
        d.arc(pts((x-r,b-r,x+r,b+r)),a,z,c,round(w*S))
    def radiation(x,b,r):
        for a in [60,180,300]:
            d.pieslice(pts((x-r,b-r,x+r,b+r)),a,a+60,y)
        ring(x,b,r*.35,(0,0,0,0),solid=True)
        ring(x,b,r*.20,y,solid=True)
    if i==0: # supply case
        line(3,15,3,27,29,27,29,15,25,10,21,10)
        line(3,15,7,10,11,10)
        line(3,17,11,17,12,20,20,20,21,17,29,17)
        for x in [7,25]:line(x,18,x,27,w=1.4)
        line(16,2,16,15,c=y,w=2.5);line(11,10,16,15,21,10,c=y,w=2.5)
    elif i==1: # dish
        line(4,8,23,25);arc(16,14,13,54,209)
        line(13,25,10,29,23,29,19,25)
        line(14,17,21,10);ring(21,10,2,y,solid=True)
        for r in [6,10]:arc(19,12,r,275,355,y)
    elif i==2: # respirator
        line(6,18,6,9,10,4,22,4,26,9,26,18,19,28,13,28,6,18)
        for x in [11,21]:ring(x,13,4);line(x-1,13,x+1,12,c=y,w=1.3)
        ring(16,22,4);line(14,22,18,22)
        line(5,17,2,19,5,25,9,23);line(27,17,30,19,27,25,23,23)
    elif i==3:
        arc(16,16,13,193,335);arc(16,16,13,13,155)
        line(21,10,27,11,28,5);line(11,22,5,21,4,27)
        radiation(16,16,7)
    elif i==4: # PDA
        line(6,4,24,4,27,7,27,25,24,28,6,28,6,3)
        line(10,8,23,8,23,22,10,22,10,7,w=1.3)
        polygon(14,11,20,15,14,19,c=y)
        line(14,25,19,25,w=1.5);line(3,9,3,22)
    elif i==5: # field tools
        line(6,27,22,11,w=4);ring(6,27,1,(0,0,0,0),solid=True)
        line(20,13,18,7,23,3,23,8,29,8,25,13,20,13)
        line(5,5,26,26);line(3,3,9,9,w=4);line(19,19,28,28,c=y,w=5)
    elif i==6: # instrument dials
        for x,b in [(8,11),(16,22),(24,15)]:
            line(x,4,x,b-4);line(x,b+4,x,28)
            ring(x,b,4,ink if x!=16 else y)
    elif i==7:
        line(16,28,3,15,3,9,7,5,12,5,16,9,20,5,25,5,29,9,29,15,16,28)
        line(2,16,10,16,13,12,16,20,19,15,23,15,c=y,w=1.7)
    elif i==8:
        radiation(12,12,11)
    elif i==9:
        line(3,28,21,28);line(6,28,12,10,18,28);line(8,23,16,23)
        ring(12,9,2,y,solid=True)
        for r in [6,10]:arc(12,9,r,140,220);arc(12,9,r,-40,40)
        line(25,27,25,12,c=y);line(21,17,25,12,29,17,c=y)
    else: # field manual
        line(5,27,5,5,8,3,26,3,26,24,8,24,5,27,8,29,26,29)
        line(9,4,9,23,w=1.4)
        line(14,11,14,9,16,7,20,7,22,9,22,12,18,15,18,17,c=y)
        ring(18,20,1.2,y,solid=True)
    return im.resize((64,64),Image.Resampling.LANCZOS)

if __name__=='__main__':
    for name,fill,stroke in [('idle','#1e1e20','#515154'),('hot','#2a2a2c','#818181'),('active','#333331','#85826b')]:
        img=Image.new('RGBA',(360,108))
        d=ImageDraw.Draw(img)
        d.polygon([(1,106),(53,1),(358,1),(306,106)],fill,stroke,width=4)
        if name=='active':
            d.line((56,4,354,4),'#dfca65',7)
        img.resize((90,27),Image.Resampling.LANCZOS).save(assets/f'panel-{name}.png')
    css=(root/'PDA by Expand.qss').read_text(encoding='utf-8-sig')
    for i,key in enumerate(actions):
        for active in [False,True]:
            glyph(i,active).save(assets/('zone-'+key+('-active' if active else '')+'.png'))
    lines=[line.replace('./PDA-Expand/action','./PDA-Expand/zone-action')
           if line.startswith('QToolButton#action') else line for line in css.splitlines()]
    assert sum('zone-action' in line for line in lines)==len(actions)
    (root/'PDA by Expand - Zone.qss').write_text('\n'.join(lines)+'\n',encoding='utf8')
