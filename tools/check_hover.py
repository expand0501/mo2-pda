"""Real Qt hover over mod list check boxes in both themes. Usage: check_hover.py <output.png>. Needs PyQt6."""
from pathlib import Path
import os
import sys
os.environ['QT_QPA_PLATFORM']='offscreen'
from PyQt6.QtCore import QPoint, QPointF, QEvent, Qt
from PyQt6.QtGui import QHoverEvent, QMouseEvent, QPainter, QPixmap, QStandardItem, QStandardItemModel
from PyQt6.QtWidgets import QApplication, QTreeView

sheets=Path(__file__).resolve().parents[1]/'stylesheets'
app=QApplication([])
shots=[]
for name in ('PDA by Expand','PDA by Expand - Zone'):
    os.chdir(sheets)
    text=(sheets/f'{name}.qss').read_text('utf-8').replace('url(./',f'url({sheets.as_posix()}/')
    app.setStyleSheet(text)
    view=QTreeView()
    view.setObjectName('modList')
    view.setRootIsDecorated(False)
    model=QStandardItemModel()
    for label,state in [('Enabled',Qt.CheckState.Checked),('Disabled',Qt.CheckState.Unchecked)]:
        item=QStandardItem(label)
        item.setCheckable(True)
        item.setCheckState(state)
        model.appendRow(item)
    view.setModel(model)
    view.resize(230,100)
    view.show()
    app.processEvents()
    port=view.viewport()
    def move(row):
        at=QPointF(view.visualRect(model.index(row,0)).center()) if row is not None else QPointF(200,90)
        g=QPointF(port.mapToGlobal(at.toPoint()))
        app.sendEvent(port,QHoverEvent(QEvent.Type.HoverMove,at,g,QPointF(-1,-1)))
        app.sendEvent(port,QMouseEvent(QEvent.Type.MouseMove,at,g,Qt.MouseButton.NoButton,
                                      Qt.MouseButton.NoButton,Qt.KeyboardModifier.NoModifier))
        app.processEvents()
        pix=view.grab()
        shots.append(pix)
        # Mean lamp color over the 18 px indicator.
        image=port.grab().toImage()
        out=[]
        for r in range(2):
            y=view.visualRect(model.index(r,0)).center().y()
            best=max((image.pixelColor(x,y) for x in range(4,17)),key=lambda c:c.red())
            out.append((best.red(),best.green(),best.blue()))
        return out
    idle=move(None)
    on=move(0)
    off=move(1)
    print(name,idle,on,off)
    assert on[1]==idle[1] and off[0]==idle[0]
    assert sum(on[0])>sum(idle[0])
    r,g,b=off[1]
    assert max(r,g,b)-min(r,g,b)<12 and r>idle[1][0]
    view.hide()
if len(sys.argv)>1:
    out=QPixmap(230*3,200)
    p=QPainter(out)
    for i,pix in enumerate(shots):
        p.drawPixmap(QPoint(i%3*230,i//3*100),pix)
    p.end()
    out.scaled(out.width()*2,out.height()*2).save(sys.argv[1])
print('PASS hover lamps')
