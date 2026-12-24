"""Original PDA graphics. Run with Pillow from any directory."""
from pathlib import Path
from random import Random
from PIL import Image, ImageDraw, ImageFont

root = Path(__file__).resolve().parents[1]
assets = root / 'stylesheets/PDA-Expand'
def save(im, name, scale=1):
    if scale > 1:
        im = im.resize(tuple(v//scale for v in im.size), Image.Resampling.LANCZOS)
    im.save(assets / (name+'.png'))

for state, strength in [('off',0),('hover',0),('on',1),('on-hot',1),('dim',.32),('partial',0)]:
    im = Image.new('RGBA',(72,72))
    d = ImageDraw.Draw(im)
    for i,c in [(1,{'hover':'#77777a','on-hot':'#d8c95a'}.get(state,'#4b4b49')),(5,'#0c0c0e'),(10,'#242423')]:
        d.rounded_rectangle((i,i,71-i,71-i),6,fill=c)
    for x in range(4,68):
        for y in range(4,68):
            u,v=(x-35.5)/4,(y-35.5)/4
            r=(abs(u)**6+abs(v)**6)**(1/6)
            if r < 5.35:
                t=max(0,1-(u*u+(v-1)**2)/55)
                rgb=(37+27*t+strength*(138+50*t),36+25*t+strength*(131+55*t),30+8*t+strength*(10+31*t))
                # Grey under the cursor: yellow is kept for enabled items.
                if state=='hover': rgb=(88+40*t,88+40*t,90+41*t)
                if state=='on-hot': rgb=[a+(b-a)*.65 for a,b in zip(rgb,(255,253,190))]
            else:
                glow=max(0,8.5-r)**2*(11 if state=='on-hot' else 6)*strength
                rgb=[min(255,a+b*glow) for a,b in zip(im.getpixel((x,y)),(1,.93,.1))]
            im.putpixel((x,y),tuple(map(int,rgb)))
    if state=='partial': d.rectangle((16,30,55,41),'#f2dc65')
    save(im,'led-'+state,4)

rng=Random(50506)
im=Image.new('L',(128,128))
im.putdata([rng.randint(29,33) for _ in range(128**2)])
save(im,'grain')
im=Image.new('RGBA',(472,96))
d=ImageDraw.Draw(im)
d.polygon([(1,90),(43,5),(470,5),(428,90)],'#1e1e20','#515154',width=4)
d.text((236,48),'A1P505-06',font=ImageFont.truetype('consola.ttf',52),anchor='mm',fill='#a4a4a6')
save(im,'serial',4)
for name,fill,edge in [('idle','#1c1c1e','#525255'),('hot','#2a2a2c','#777778'),('active','#262628','#727276')]:
    im=Image.new('RGBA',(360,120))
    d=ImageDraw.Draw(im)
    for j,c in enumerate([edge,'#49494b','#38383b',fill] if name=='active' else [edge,fill]):
        a=4*j
        d.polygon([(2*a,119-a),(64+a,a),(359-2*a,a),(295-a,119-a)],c)
    save(im,'tab-'+name,4)
im=Image.new('RGBA',(96,96))
d=ImageDraw.Draw(im)
for i,c in [(0,'#49494b'),(4,'#101012'),(10,'#363639'),(14,'#1e1e20')]:
    b=95-i
    d.polygon([(i,i+20),(i+20,i),(b-20,i),(b,i+20),(b,b-20),(b-20,b),(i+20,b),(i,b-20)],c)
save(im,'frame',4)
im=Image.new('RGBA',(48,48))
ImageDraw.Draw(im).polygon([(5,14),(43,14),(24,34)],'#bdbdbd')
for n in ['down','right','up','left']:
    save(im,n,4)
    im=im.transpose(Image.Transpose.ROTATE_90)
im=Image.new('RGBA',(32,32))
for y in [6,15,24]: ImageDraw.Draw(im).line((4,y,28,y),'#878788',3)
save(im,'grip',4)
im=Image.new('RGBA',(64,64))
d=ImageDraw.Draw(im)
d.ellipse((6,6,42,42),outline='#a5a5a7',width=6)
d.line((38,38,57,57),'#a5a5a7',7)
save(im,'search',4)
im=Image.new('RGBA',(288,96))
d=ImageDraw.Draw(im)
for i,c in enumerate(['#abc797','#dc956e','#e2c570']):
    x=i*96
    d.polygon([(x+a,b) for a,b in [(30,12),(52,12),(28,42),(52,42),(5,83),(21,52),(1,52)]],c)
    d.line((x+51,48,x+76,48),c,6)
    if i!=1: d.line((x+63,35,x+63,61),c,6)
    if i==2: d.line((x+51,72,x+76,72),c,6)
im.save(root/'docs/previews/conflict-concepts.png')

for name in ('add','remove','up','down','reset'):
    icon=Image.new('RGBA',(64,64))
    pen=ImageDraw.Draw(icon)
    def stroke(*coords):
        pen.line([c*4 for c in coords],'#d4d5d0',6,joint='curve')
    if name in ('add','remove'):
        stroke(2,8,14,8)
        if name=='add': stroke(8,2,8,14)
    elif name=='reset':
        pen.arc((10,10,54,54),205,492,'#dfca73',6)
        stroke(2,2,2,7,7,7)
    else:
        stroke(8,2,8,14)
        stroke(3,7,8,2,13,7)
        if name=='down': icon=icon.transpose(Image.Transpose.FLIP_TOP_BOTTOM)
    save(icon,'exec-'+name,4)

# Paired selector lamps. The selected lens contains a solid disc.
for state,edge,lens in [
        ('off','#565657','#29292a'),('off-hot','#97978d','#393938'),
        ('on','#92875b','#e6d14e'),('on-hot','#dfcb70','#f6e575'),
        ('dim','#484847','#887e40')]:
    im=Image.new('RGBA',(72,72))
    d=ImageDraw.Draw(im)
    for inset,color in [(2,edge),(6,'#101012'),(12,'#343328' if state.startswith('on') else '#19191b'),(17,lens)]:
        d.ellipse((inset,inset,71-inset,71-inset),fill=color)
    if state.startswith('on'):
        d.ellipse((22,22,49,49),fill='#f6e86a')
        d.arc((19,19,52,52),205,320,fill='#fff8ac',width=4)
    else:
        d.arc((17,17,54,54),32,145,fill='#5c5b52',width=3)
    save(im,'selector-'+state,4)
