"""Real Qt controls with sample missing-metadata and active download states."""
from pathlib import Path
import os, sys
from types import SimpleNamespace
os.environ['QT_QPA_PLATFORM']='offscreen'
from PyQt6.QtWidgets import (QApplication,QWidget,QTreeWidget,QTreeWidgetItem,QRadioButton,
    QPushButton,QVBoxLayout,QHBoxLayout,QStyle,QStyledItemDelegate)
from PyQt6.QtGui import QColor,QBrush,QFontDatabase,QPixmap,QPainter
from PyQt6.QtCore import Qt
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'plugins'))
sys.modules['mobase']=SimpleNamespace(IPlugin=object)
from PDAColumnIcons import PanelStyle
os.chdir(root/'stylesheets')
app=QApplication([])
app.setStyle('Fusion')
for face in ('bahnschrift','segoeui'):
    QFontDatabase.addApplicationFont(str(Path(os.environ['WINDIR'])/'Fonts'/(face+'.ttf')))
css=Path('PDA by Expand.qss').read_text(encoding='utf8')
app.setStyleSheet(css.split('/* Downloads and Filters */')[0])
w=QWidget()
w.resize(656,228)
layout=QVBoxLayout(w)
refresh=QPushButton('Refresh')
refresh.setObjectName('btnRefreshDownloads')
layout.addWidget(refresh,alignment=Qt.AlignmentFlag.AlignLeft)
view=QTreeWidget()
view.setObjectName('downloadView')
view.setRootIsDecorated(False)
view.setAlternatingRowColors(True)
view.setHeaderLabels(['Name','Status','Size','Filetime'])
view.header().setStretchLastSection(False)
for i,width in enumerate((362,65,98,106)): view.setColumnWidth(i,width)
layout.addWidget(view)
class Progress(QStyledItemDelegate):
    called=False
    def paint(self,painter,opt,index):
        if index.column()==1 and index.row()==3:
            self.called=True
            painter.fillRect(opt.rect.adjusted(4,8,-42,-8),QColor('#aa963c'))
        else:
            super().paint(painter,opt,index)
progress=Progress(view)
view.setItemDelegate(progress)
for i,(title,state,color) in enumerate([('Archive','Downloaded','#008000'),
    ('Sky textures','Paused','#800000'),('Audio pack','Uninstalled','#808000'),
    ('Interface pack','','')]):
    item=QTreeWidgetItem(view,[title+'.zip',state,'123.46 MB','28-Dec-26 23:59'])
    if color:
        item.setForeground(1,QBrush(QColor(color)))
        item.setIcon(0,w.style().standardIcon(QStyle.StandardPixmap.SP_MessageBoxWarning))
row=QHBoxLayout()
layout.addLayout(row)
buttons=[]
for name in ('And','Or'):
    btn=QRadioButton(name)
    btn.setObjectName('filters'+name)
    row.addWidget(btn)
    buttons.append(btn)
row.addStretch()
buttons[0].setChecked(True)
w.show()
app.processEvents()
view.clearFocus()
before=w.grab()
app.setStyleSheet(css)
app.processEvents()
panel=PanelStyle(w)
panel.attach(root/'stylesheets/PDA-Expand')
app.processEvents()
progress.called=False
after=w.grab()
assert progress.called and not refresh.icon().isNull()
assert view.columnWidth(1)>85 and view.columnWidth(3)>110
assert view.columnWidth(0)>=200
assert any(after.toImage().pixelColor(x,y).name()=='#a4b99b' for x in range(250,480) for y in range(65,112))
buttons[1].click()
assert not buttons[0].isChecked() and buttons[1].isChecked()
out=root/'docs/previews'
assert after.save(str(out/'downloads.png'))
pair=QPixmap(w.width(),w.height()*2+6)
pair.fill(QColor('#101012'))
pen=QPainter(pair)
pen.drawPixmap(0,0,before)
pen.drawPixmap(0,w.height()+6,after)
pen.end()
pair.save(str(out/'downloads-comparison.png'))
selector=QPixmap(200,72)
selector.fill(QColor('#19191b'))
pen=QPainter(selector)
for i in range(2):
    buttons[i].setChecked(True)
    for j,btn in enumerate(buttons):
        pen.drawPixmap(12+j*92,5+i*32,btn.grab())
pen.end()
selector.save(str(out/'selectors.png'))
selector.scaledToWidth(600).save(str(root.parents[1]/'reports/pda-selectors-zoom.png'))
panel.detach()
assert view.columnWidth(1)==65 and view.itemDelegateForColumn(1) is None
print('PASS Downloads colors, native progress, width restoration and exclusive switches')
