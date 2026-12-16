"""Reproduce MO2 2.5.2 HTML and native delegate dispatch in offscreen PyQt."""
import os
import sys
from pathlib import Path
from types import SimpleNamespace
os.environ['QT_QPA_PLATFORM']='offscreen'
from PyQt6.QtCore import QEvent, Qt
from PyQt6.QtGui import QFontDatabase, QHelpEvent
from PyQt6.QtWidgets import QApplication,QTreeWidget,QTreeWidgetItem,QStyledItemDelegate,QToolTip
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'plugins'))
sys.modules['mobase']=SimpleNamespace(IPlugin=object)
import PDAColumnIcons as plugin

app=QApplication([])
os.chdir(root/'stylesheets')
for face in ['bahnschrift','segoeui']:
    QFontDatabase.addApplicationFont(str(Path(os.environ['WINDIR'])/'Fonts'/(face+'.ttf')))
app.setStyleSheet(Path('PDA by Expand.qss').read_text(encoding='utf-8-sig'))
class NativeHelp(QStyledItemDelegate):
    def helpEvent(self,event,view,option,index):
        text=index.data(Qt.ItemDataRole.ToolTipRole) or ''
        QToolTip.showText(event.globalPos(),text,view)
        event.setAccepted(bool(text))
        return True

def html(items):
    return '<table>'+''.join(f'<tr><td><img src=":/MO/gui/content/{key}" width=32/></td><td valign="middle">{name}</td></tr>' for key,name in items)+'</table>'
from PyQt6.QtWidgets import QMainWindow
win=QMainWindow()
tree=QTreeWidget(win)
win.setCentralWidget(tree)
tree.setObjectName('modList')
tree.setColumnCount(11)
win.resize(750,300)
native=NativeHelp(tree)
tree.setItemDelegateForColumn(3,native)
data=[[('texture','Textures'),('script','Scripts'),('menu','MCM'),('inifile','Configs')],
      [('interface','Interface'),('mesh','Meshes'),('sound','Sounds')],[('other','Other')]]
for items in data:
    item=QTreeWidgetItem(tree,['Example'])
    item.setToolTip(3,html(items))
QTreeWidgetItem(tree,['Empty'])
win.show()
app.processEvents()
panels=plugin.PanelStyle(win)
panels.attach(Path('PDA-Expand'))
def hover(row):
    idx=tree.model().index(row,3)
    pos=tree.visualRect(idx).center()
    viewport=tree.viewport()
    event=QHelpEvent(QEvent.Type.ToolTip,pos,viewport.mapToGlobal(pos))
    QApplication.sendEvent(viewport,event)
    app.processEvents()
    return QToolTip.text()
for i in (0,1,2):
    tip=hover(i)
    if i==2:
        assert tip==html(data[i]),tip
        continue
    assert tip.count('width="22"')==len(data[i]),tip
    for key,label in data[i]:
        assert 'pda-'+key+'.png' in tip and label in tip
    if i==0:
        popup=next(w for w in app.topLevelWidgets() if w.windowType()==Qt.WindowType.ToolTip and w.isVisible())
        assert popup.grab().save(str(root/'docs/previews/content-tooltip.png'))
hover(3)
panels.detach()
assert hover(0)==html(data[0])
print('PASS seven content types, unknown fallback, empty hover, detach')
