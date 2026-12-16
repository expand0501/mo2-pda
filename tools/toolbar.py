"""Toolbar B. Keep the notification count under MO2 control."""
from pathlib import Path
from math import sin,cos,pi
from PIL import Image, ImageDraw

S=8
actions="actionInstallMod actionNexus actionAdd_Profile action_Refresh actionModify_Executables actionTool actionSettings actionEndorseMO actionNotifications actionUpdate actionHelp".split()

controls=['listOptionsBtn','openFolderMenu','restoreModsButton','saveModsButton','startButton','linkButton','dataTabRefresh','displayCategoriesBtn','folder','debug','information','warning','problem','version_date','update_available']

def icon(i,active):
    x=y=16
    unit=1
    im=Image.new('RGBA',(32*S,32*S))
    d=ImageDraw.Draw(im)
    ink='#f5df74' if active else '#c9c9c5'
    w=1.8
    gold='#edda62'
    def p(a,b):return (round(S*(x+(a-16)*unit)),round(S*(y+(b-16)*unit)))
    def l(*pts,c=ink,t=w):d.line([p(*a) for a in pts],c,round(t*S*unit),joint='curve')
    def e(a,b,r,h=None,c=ink,fill=None,t=w):
        if h is None:h=r
        d.ellipse([p(a-r,b-h),p(a+r,b+h)],fill,c,round(t*unit*S))
    l((1,9),(1,4),(4,1),(9,1),c='#646568',t=1)
    l((23,31),(28,31),(31,28),(31,23),c='#646568',t=1)
    if i==0:
        l((5,14),(5,26),(27,26),(27,14),(22,14))
        l((5,14),(10,14)); l((16,3),(16,19),c=gold)
        l((10,13),(16,19),(22,13),c=gold)

    if i in [1,9]:
        e(16,16,12);e(16,16,5,12);l((5,16),(27,16))
        if i==9:
            e(24,23,8,c=(0,0,0,0),fill=(0,0,0,0))
            l((24,29),(24,17));l((18,23),(24,17),(30,23))
    if i==2:
        l((3,7),(29,7),(29,25),(3,25),(3,7))
        e(10,13,2.6,fill=ink);l((6,21),(7,18),(13,18),(14,21))
        for j in [12,16,20]:l((17,j),(25 if j!=20 else 22,j),t=1.6)
    if i==3:
        for a in [0,pi]:
            l(*[(16+10*cos(a+j*pi/36),16+10*sin(a+j*pi/36)) for j in range(2,32)])
            l(*[(16+X*cos(a)-Y*sin(a),16+X*sin(a)+Y*cos(a)) for X,Y in [(-9,11),(-9,4),(-2,4)]])
    if i==4:
        e(16,16,10); e(16,16,4)
        for j in range(8):
            a=j*pi/4
            l(*[(16+r*cos(a),16+r*sin(a)) for r in (9,13)],t=4)
    if i==5:
        l((5,9),(12,9),(12,5),(14,3),(18,3),(20,5),(20,9),(26,9),(26,15),(23,15),(21,17),(21,20),(23,22),(26,22),(26,27),(5,27),(5,21),(9,21),(11,19),(11,16),(9,14),(5,14),(5,9))
    if i==6:
        l((5,27),(21,11),t=w+2)
        l((21,11),(20,6),(23,4),(23,9),(28,9),(26,12),(21,11))
        l((5,5),(28,28));l((18,18),(27,27),t=w+3);l((4,4),(9,9),t=4)
    if i==7:
        pts=[(16+11*sin(a)**3,15-.7*(13*cos(a)-5*cos(2*a)-2*cos(3*a)-cos(4*a))) for a in [j*pi/50 for j in range(101)]]
        l(*pts)
    if i==8:
        c=gold
        l((3,26),(16,4),(29,26),(3,26),c=c)
        l((16,12),(16,19),c=c,t=2.5);e(16,22,1.2,c=c,fill=c)
    if i==10:
        e(16,16,12);l((12,13),(12,11),(14,9),(18,9),(20,11),(20,14),(16,17),(16,19))
        e(16,23,1.2,fill=ink)
    if i>=11:
        im.paste((0,0,0,0),(0,0,32*S,32*S))
        if i==11:
            for a,b in [(9,7),(22,16),(13,25)]:
                l((3,b),(29,b),t=2.5)
                d.rectangle([p(a-3,b-3),p(a+3,b+3)],ink)
        elif i==12:
            l((3,25),(3,6),(12,6),(16,10),(27,10),(27,14),t=2.6)
            l((3,25),(8,14),(30,14),(25,25),(3,25),t=2.6)
        elif i==13:
            l((13,4),(4,12),(13,20),t=3)
            l((5,12),(18,12),(24,14),(27,19),(27,25),(23,28),(15,28),t=3)
        elif i==14:
            l((3,18),(3,27),(29,27),(29,18),t=3)
            l((16,3),(16,20),c=gold,t=3)
            l((8,13),(16,21),(24,13),c=gold,t=3)
        elif i==15:
            l((9,4),(27,16),(9,28),(9,4),(11,5),c=gold,t=3)
        elif i==16:
            l((4,26),(4,17),(8,13),(26,13),t=3)
            l((18,5),(26,13),(18,21),t=3)
        elif i==17:
            for a in [0,pi]:
                l(*[(16+11*cos(a+j*pi/36),16+11*sin(a+j*pi/36)) for j in range(2,32)],t=3)
                l(*[(16+X*cos(a)-Y*sin(a),16+X*sin(a)+Y*cos(a)) for X,Y in [(-10,12),(-10,4),(-2,4)]],t=3)
        elif i==18:
            l((3,5),(29,5),(19,16),(19,25),(13,28),(13,16),(3,5),(6,5),t=2.7)
        elif i==19:
            l((3,26),(3,6),(13,6),(16,10),(29,10),(29,26),(2,26),t=2.6)
            l((4,14),(28,14),t=2)
        elif i==20:
            l((4,7),(13,16),(4,25),c='#adc598',t=3)
            l((15,25),(28,25),c='#adc598',t=3)
        elif i==21:
            e(16,16,13,t=2.6)
            l((16,14),(16,24),t=3.5)
            e(16,9,1.8,fill=ink)
        elif i==22:
            l((2,27),(16,3),(30,27),(2,27),(4,24),c=gold,t=2.7)
            l((16,12),(16,19),c=gold,t=3)
            e(16,23,1.5,c=gold,fill=gold)
        elif i==23:
            red='#f08b78'
            l(*[(16+14*cos((j+.5)*pi/4),16+14*sin((j+.5)*pi/4)) for j in range(9)],c=red,t=2.7)
            l((11,11),(21,21),c=red,t=3)
            l((11,21),(21,11),c=red,t=3)
        elif i==24:
            l((4,6),(28,6),(28,28),(4,28),(4,5),t=2.6)
            l((4,12),(28,12),t=2.5)
            for x in [10,22]: l((x,2),(x,9),t=3)
            for x in [10,16,22]: e(x,19,1.5,fill=ink)
        elif i==25:
            l(*[(16+r*sin(j*pi/5),16-r*cos(j*pi/5)) for j in range(11) for r in [7 if j%2 else 14]],c=gold,t=2.7)
    if i==8:
        # MO2 paints a count in the bottom-right quadrant.
        im=im.resize((202,202),Image.Resampling.LANCZOS)
        canvas=Image.new('RGBA',(256,256))
        canvas.paste(im,(0,0))
        im=canvas
    return im.resize((64,64),Image.Resampling.LANCZOS)

if __name__=='__main__':
    assets=Path(__file__).resolve().parents[1]/'stylesheets/PDA-Expand'
    for i,name in enumerate(actions+controls):
        if name=='folder': continue  # generated by data_icons.py
        for active in ((False,True) if i<19 else (False,)):
            suffix='-active' if active else ''
            icon(i,active).save(assets/(name+suffix+'.png'))


def filter_icon(checked, active):
    image=Image.new('RGBA',(26*S,16*S))
    draw=ImageDraw.Draw(image)
    color='#f5df74' if active else '#c9c9c5'
    def path(points):
        draw.line([(round(x*S),round(y*S)) for x,y in points],color,round(1.5*S),joint='curve')
    path([(1,2),(14,2),(9,8),(9,13),(6,14),(6,8),(1,2),(2,2)])
    path([(22,4),(18,8),(22,12)] if checked else [(18,4),(22,8),(18,12)])
    return image.resize((26,16), Image.Resampling.LANCZOS)


if __name__=='__main__':
    for checked,action in [(False,'open'),(True,'close')]:
        for active,suffix in [(False,''),(True,'-active')]:
            filter_icon(checked,active).save(assets/f'filter-{action}{suffix}.png')
