"""Draw the three MO2 delegate icon families at a 16 px design size."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from math import sin,cos,pi

root=Path(__file__).resolve().parents[1]
out=root/'stylesheets/PDA-Expand'
sets=[
('CONFLICTS','emblem_conflict_overwrite emblem_conflict_overwritten emblem_conflict_mixed emblem_conflict_redundant archive_loose_conflict_overwrite archive_loose_conflict_overwritten archive_conflict_winner archive_conflict_loser archive_conflict_mixed',
 'Winning|Losing|Mixed|Redundant|Archive / loose +|Archive / loose −|Archive +|Archive −|Archive mixed'),
('FLAGS','emblem_backup problem emblem_notendorsed emblem_notes emblem_hidden_files alternate_game tracked',
 'Backup|Invalid|Not endorsed|Notes|Hidden files|Alternate game|Tracked'),
('CONTENT','interface texture mesh script sound menu inifile',
 'Interface|Textures|Meshes|Scripts|Sounds|MCM|Configs')]
ink='#d4d5d0'
amber='#ebd069'
S=8
def icon(group,i):
    im=Image.new('RGBA',(16*S,16*S))
    d=ImageDraw.Draw(im)
    def pt(x,y):return (round(x*S),round(y*S))
    def line(*points,c=ink,w=1.45):
        d.line([pt(*p) for p in points],c,round(w*S),joint='curve')
    def fill(*points,c=ink):d.polygon([pt(*p) for p in points],c)
    def circle(x,y,r,c=ink,solid=False):
        d.ellipse([pt(x-r,y-r),pt(x+r,y+r)],c if solid else None,c,11)
    def rect(x,y,a,b,c=ink,solid=False):
        d.rectangle([pt(x,y),pt(a,b)],c if solid else None,c,11)
    if group==0:
        winning=i in (0,4,6)
        mixed=i in (2,8)
        c=amber if mixed else '#a8d190' if winning else '#ef9978'
        if i==3:
            fill((7,1),(13,1),(8.5,6),(13,6),(3,15),(6,9),(2,9),c='#a5a5a7')

        else:
            if i<4: fill((5,1),(10,1),(6,6),(10,6),(1,15),(3.8,9),(.4,9),c=c)
            elif i<6:
                fill((4,1),(9,1),(5,5),(9,5),(1,12),(3,7),(.3,7),c=c)
                line((1,11),(1,14),(9,14),(9,11),c=c)
            else:
                rect(1,3,8,13,c)
                line((1,6),(8,6),c=c)
                line((4.5,8),(4.5,11),c=c)
            y=5 if mixed else 8
            line((9.5,y),(15.5,y),c=c,w=1.8)
            if winning or mixed:line((12.5,y-3),(12.5,y+3),c=c,w=1.8)
            if mixed:line((9.5,12),(15.5,12),c=c,w=1.8)
    elif group==1:
        if i==0:
            rect(2,5,14,14);rect(1,2,15,5);line((6,8),(10,8))
        if i==1:
            line((1,14),(8,1),(15,14),(1,14),c='#ff9279')
            line((8,5.5),(8,10),c='#ff9279',w=1.8);circle(8,12,.85,'#ff9279',True)
        if i==2:
            line((8,14),(1.5,7),(1.5,4),(4,2),(6,2),(8,4),(10,2),(12,2),(14.5,4),(14.5,7),(8,14))
            line((2,14),(14,2),c=amber,w=2)
        if i==3:
            line((2,1.5),(14,1.5),(14,10),(10,14.5),(2,14.5),(2,1.5),c=amber)
            line((10,14),(10,10),(14,10),c=amber)
            for y in (5,8):line((4,y),(11,y),c=amber)
        if i==4:
            line((1,8),(5,4),(11,4),(15,8),(11,12),(5,12),(1,8))
            circle(8,8,2);line((2,14),(14,2),c=amber,w=2)
        if i==5:
            line((1,5),(14,5),(11,2));line((15,11),(2,11),(5,14))
        if i==6:
            circle(8,8,5,amber);circle(8,8,1.4,amber,True)
            for a,b in [(0,1),(0,-1),(1,0),(-1,0)]:line((8+a*4,8+b*4),(8+a*7.5,8+b*7.5),c=amber)
    else:
        if i==0:
            rect(1,2,15,14);line((1,5),(15,5));line((6,5),(6,14))
        if i==1:
            for y in range(3):
                for x in range(3):
                    if (x+y)%2==0:rect(1+4.5*x,1+4.5*y,5.3+4.5*x,5.3+4.5*y,solid=True)
            rect(1,1,14.5,14.5)
        if i==2:
            line((8,1),(14,4.5),(14,11.5),(8,15),(2,11.5),(2,4.5),(8,1))
            line((2,4.5),(8,8),(14,4.5));line((8,8),(8,15))
        if i==3:
            line((5,4),(1,8),(5,12));line((11,4),(15,8),(11,12));line((9,2),(7,14))
        if i==4:
            fill((1,6),(4,6),(8,2),(8,14),(4,10),(1,10))
            for r in (4,7): d.arc([pt(7.6-r,8-r),pt(7.6+r,8+r)],-49,49,ink,12)
        if i==5:
            for x,y in [(5,3),(11,8),(7,13)]:
                line((1,y),(15,y),w=1.15);rect(x-1.5,y-1.5,x+1.5,y+1.5,solid=True)
        if i==6:
            line((3,1),(10,1),(13,4),(13,15),(3,15),(3,1))
            for y in (6,9,12):line((5,y),(11,y))
    return im.resize((64,64),Image.Resampling.LANCZOS)

sheet=Image.new('RGB',(852,396),'#19191b')
draw=ImageDraw.Draw(sheet)
for g,(title,keys,labels) in enumerate(sets):
    x=284*g
    draw.text((x+18,15),title,amber,ImageFont.truetype('consolab.ttf',16))
    for i,(key,label) in enumerate(zip(keys.split(),labels.split('|'),strict=True)):
        im=icon(g,i)
        if g==2:
            # Add one logical pixel on each side without changing MO2 column widths.
            tile=im.resize((56,56),Image.Resampling.LANCZOS)
            im=Image.new('RGBA',(64,64))
            im.paste(tile,(4,4))
        im.save(out/('pda-'+key+'.png'))
        y=46+38*i
        draw.rectangle((x+7,y,x+278,y+36),fill='#242426' if i%2 else '#202022')
        for size,offset in [(26,17),(16,60)]:
            tile=im.resize((size,size),Image.Resampling.LANCZOS)
            sheet.paste(tile,(x+offset,y+(36-size)//2),tile)
        draw.text((x+91,y+18),label,ink,ImageFont.truetype('segoeui.ttf',15),anchor='lm')
sheet.save(root/'docs/previews/columns.png')
