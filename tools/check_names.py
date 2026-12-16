"""Compare the label raster against native indicator geometry on both Qt styles."""
from pathlib import Path
import os
os.environ['QT_QPA_PLATFORM']='offscreen'
from PySide6.QtCore import Qt,QPoint
from PySide6.QtWidgets import QApplication,QTreeWidget,QTreeWidgetItem
from PySide6.QtGui import QFontDatabase
from PySide6.QtTest import QTest

root=Path(__file__).resolve().parents[1]
os.chdir(root/'stylesheets')
app=QApplication([])
QFontDatabase.addApplicationFont(str(Path(os.environ['WINDIR'])/'Fonts/bahnschrift.ttf'))
css=Path('PDA by Expand.qss').read_text(encoding='utf-8-sig')
rule='QTreeView#modList::indicator {position: relative; left: -3px;}'
assert rule in css
names=['Warfare Patch','G.A.M.M.A. AI Rework','274- Dark Signal Audio Pack','Limited Stashes','Журнал']
def render(sheet,indent):
    app.setStyleSheet(sheet)
    w=QTreeWidget()
    w.setObjectName('modList')
    w.setHeaderHidden(True)
    w.setRootIsDecorated(indent)
    w.setFocusPolicy(Qt.NoFocus)
    w.setAlternatingRowColors(True)
    w.resize(350,175)
    rows=[]
    for i,text in enumerate(names):
        item=QTreeWidgetItem(w,[text])
        item.setCheckState(0,Qt.Checked if i%2==0 else Qt.Unchecked)
        rows.append(item)
    w.show()
    app.processEvents()
    image=w.viewport().grab().toImage()
    rects=[w.visualItemRect(item) for item in rows]
    x=rects[0].left()
    y=rects[0].center().y()
    yellow=[i for i in range(x,x+20) if image.pixelColor(i,y).red()>145 and image.pixelColor(i,y).blue()<135]
    center=(min(yellow)+max(yellow))//2
    for item,rect in zip(rows,rects):
        old=item.checkState(0)
        QTest.mouseClick(w.viewport(),Qt.LeftButton,pos=QPoint(center,rect.center().y()))
        assert old!=item.checkState(0)
    if rule in sheet:
        from PySide6.QtWidgets import QLineEdit
        rows[0].setFlags(rows[0].flags() | Qt.ItemIsEditable)
        w.editItem(rows[0],0)
        app.processEvents()
        editor=w.findChild(QLineEdit)
        assert editor.contentsRect().height() >= editor.fontMetrics().height(), (editor.geometry(),editor.fontMetrics().height())
        if indent and style=='Fusion':
            w.viewport().grab().save(str(root/'docs/previews/rename.png'))
    w.close()
    return image,rects,center
for style in ['Fusion','Windows']:
    if not app.setStyle(style): continue
    for indent in [False,True]:
        orig,areas,x=render(css.replace(rule,''),indent)
        now,rects,new_x=render(css,indent)
        assert rects==areas and x-new_x==3
        for rect in rects:
            area=rect.adjusted(x+10-rect.left(),0,0,0)  # exclude the original LED and its inset
            assert orig.copy(area)==now.copy(area), (style,indent,rect)
        print(style,indent,'labels unchanged, LED shift',new_x,'vs',x)
        if style=='Fusion' and indent:
            now.copy(0,0,350,rects[-1].bottom()+1).save(str(root/'docs/previews/names.png'))
