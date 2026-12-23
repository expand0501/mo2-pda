"""Check the update and downgrade icons on collapsed separators. PyQt6; the MO2 delegate is simulated.

Optional argument: a path for a picture of the rows."""
import os
import sys
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

os.environ['QT_QPA_PLATFORM']='offscreen'
from PyQt6.QtCore import QRect, QSize, Qt, QUrl
from PyQt6.QtGui import QColor, QFont, QFontDatabase, QIcon, QPixmap
from PyQt6.QtWidgets import (QApplication, QItemDelegate, QMainWindow, QStyle, QTreeWidget,
                             QTreeWidgetItem)

root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'plugins'))
sys.modules['mobase']=SimpleNamespace(IPlugin=object)
import PDAColumnIcons as plugin

app=QApplication([])
for name in ('bahnschrift.ttf','segoeui.ttf'):
    QFontDatabase.addApplicationFont(str(Path(os.environ['WINDIR'])/'Fonts'/name))
app.setStyleSheet(QUrl.fromLocalFile(str(root/'stylesheets/PDA by Expand.qss')).toString())
native={}
for name,colour in [('version_date','lime'),('update_available','magenta'),('warning','cyan')]:
    pix=QPixmap(16,16)
    pix.fill(QColor(colour))
    native[':/MO/gui/'+name]=QIcon(pix)


class ModListVersionDelegate(QItemDelegate):
    """Same steps as modlistversiondelegate.cpp in MO2 2.5.2."""
    enabled=True
    def paint(self,painter,option,index):
        view=self.parent()
        view.itemDelegate().paint(painter,option,index)
        group=view.itemFromIndex(index.siblingAtColumn(0))
        if not self.enabled or not group.childCount() or group.isExpanded():
            return
        kinds={group.child(i).data(0,Qt.ItemDataRole.UserRole) for i in range(group.childCount())}
        margin=view.style().pixelMetric(QStyle.PixelMetric.PM_FocusFrameHMargin,None,view)+1
        left=option.rect.x()
        for name in ('update_available','warning'):
            if name in kinds:
                native[':/MO/gui/'+name].paint(painter,QRect(left,option.rect.y(),16+2*margin,option.rect.height()))
                left+=16+margin


win=QMainWindow()
tree=QTreeWidget(win)
tree.setObjectName('modList')
tree.setColumnCount(11)
tree.setHeaderLabels(['Mod Name']+['']*6+['Version']+['']*3)
for col in range(11):
    if col not in (0,7): tree.hideColumn(col)
tree.setColumnWidth(0,300)
tree.setAlternatingRowColors(True)
version=ModListVersionDelegate(tree)
tree.setItemDelegateForColumn(7,version)
win.setCentralWidget(tree)
win.resize(460,260)
groups={}
for title,kinds in [('Update',['version_date','update_available']),('Downgrade',['warning']),
                    ('Both',['warning','update_available']),('Neither',['version_date'])]:
    group=QTreeWidgetItem(tree,[title])
    group.setTextAlignment(0,Qt.AlignmentFlag.AlignCenter)
    groups[title]=group
    for kind in kinds:
        row=QTreeWidgetItem(group,['Mod'])
        row.setText(7,'16-Dec-26')
        row.setData(0,Qt.ItemDataRole.UserRole,kind)
        row.setIcon(7,native[':/MO/gui/'+kind])
        font=QFont()
        font.setBold(kind!='version_date')
        row.setFont(7,font)
win.show()
app.processEvents()

def colours(title):
    rect=tree.visualRect(tree.indexFromItem(groups[title],7))
    image=tree.viewport().grab(rect).toImage()
    return {image.pixelColor(x,y).name() for x in range(image.width()) for y in range(image.height())}
def yellow(found):
    return any(c[1:3]>'c0' and c[3:5]>'a0' and c[5:]<'90' for c in found)
NATIVE={'#ff00ff','#00ffff'}

assert NATIVE<=colours('Both')
plain=colours('Neither')
with patch.object(plugin,'native_icon',lambda path:native.get(path) or QIcon(path)):
    panels=plugin.PanelStyle(win)
    panels.attach(root/'stylesheets/PDA-Expand')
cell=next(c for _,col,c in panels.cells if col==7)
for title in ('Update','Downgrade','Both'):
    found=colours(title)
    assert not NATIVE & found, title
    assert yellow(found), title
assert colours('Neither')==plain
if len(sys.argv)>1:
    assert win.grab().save(sys.argv[1])
# Expanded groups draw no summary, and a disabled MO2 setting stays respected.
groups['Update'].setExpanded(True)
assert not yellow(colours('Update')) and not NATIVE & colours('Update')
groups['Update'].setExpanded(False)
version.enabled=False
assert not yellow(colours('Both')) and not NATIVE & colours('Both')
version.enabled=True
assert not cell.failed
panels.detach()
assert NATIVE<=colours('Both')
print('Group icons: OK')
