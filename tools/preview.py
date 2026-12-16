"""Render the shipped QSS against offscreen Qt widgets with illustrative data."""
import os, re
from pathlib import Path
os.environ['QT_QPA_PLATFORM']='offscreen'
from PySide6.QtCore import Qt, qVersion
from PySide6.QtGui import QPainter, QFontDatabase
from PySide6.QtWidgets import *

root=Path(__file__).resolve().parents[1]
os.chdir(root/'stylesheets')
out=root/'docs/previews'
style=Path('PDA by Expand.qss').read_text(encoding='utf-8-sig')
for path in re.findall(r'url\((.*?)\)',style):
    assert Path(path).is_file(), path
app=QApplication([])
for font in ['bahnschrift.ttf','segoeui.ttf','segoeuib.ttf']:
    assert QFontDatabase.addApplicationFont(str(Path(os.environ['WINDIR'])/'Fonts'/font))>=0
app.setStyle('Fusion')
app.setStyleSheet(style)
w=QMainWindow()
w.resize(1280,724)
for title in ['File','View','Tools','Help']:
    w.menuBar().addMenu(title)
bar=w.addToolBar('Tools')
bar.setObjectName('toolBar')
from toolbar import actions
from PySide6.QtCore import QSize
from PySide6.QtGui import QIcon
bar.setIconSize(QSize(32,32))
for index,name in enumerate(actions):
    if index==7:
        spacer=QWidget()
        spacer.setSizePolicy(QSizePolicy.Expanding,QSizePolicy.Preferred)
        bar.addWidget(spacer)
        bar.addSeparator()
    dummy=QToolButton()
    dummy.setObjectName(name)
    w.style().polish(dummy)
    icon=dummy.icon()
    assert not icon.isNull(),name
    for mode,suffix in [(QIcon.Normal,''),(QIcon.Active,'-active')]:
        expected=QIcon(f'PDA-Expand/{name}{suffix}.png')
        assert icon.pixmap(32,32,mode).toImage()==expected.pixmap(32,32).toImage(),(name,suffix)
    bar.addAction(icon,name)
center=QWidget()
w.setCentralWidget(center)
grid=QGridLayout(center)
grid.setColumnStretch(0, 3)
grid.setColumnStretch(1, 2)
for col,items in enumerate([['Profile','G.A.M.M.A.','Folders'],['','Anomaly DX11 (AVX)','Run']]):
    row=QHBoxLayout()
    grid.addLayout(row,0,col)
    if items[0]: row.addWidget(QLabel(items[0]))
    combo=QComboBox()
    combo.addItem(items[1])
    row.addWidget(combo,1)
    row.addWidget(QPushButton(items[2]))
    edit=QLineEdit()
    edit.setObjectName(['modFilterEdit','downloadFilterEdit'][col])
    edit.setPlaceholderText(['Filter mods','Filter downloads'][col])
    grid.addWidget(edit,2,col)
class ModListView(QTreeWidget):
    pass
tree=ModListView()
grid.addWidget(tree,1,0)
tree.setObjectName('modList')
tree.setHeaderLabels(['Mod name','Conflicts','Category','Version','Priority'])
tree.setColumnWidth(0,360)
tree.setColumnWidth(1,56)
tree.setColumnWidth(2,142)
tree.setAlternatingRowColors(True)
names=['Minimal Loading Screen','SoC Style PDA','PDA Notification Sounds','Fatal Error PDA Icon Fix','HD PDA Icons Overhaul','Pickup Dot Hint','Quest Item Tooltip','Compact Magazine Icons','Compact Weapon Upgrade Kits','Campfire Expanded','Revival System','Technician Repairs','Psy Stress Remake','Smokes & Alcohol Psy Relief','Stimulant Tolerance','Drop Condition Overhaul','Furniture Debloat','Dialog Greetings','Artifact Visibility','NPC Portraits Fix','Taskboard']
versions='1.0.0 1.1.0 1.0.2 0.1.14 1.0.0 2.3 1.0.4 1.0.0 1.0.1 2.2.3 1.7.2 1.4.4 1.7.1 1.0.0 1.0.0 1.2.3 1.0.3 1.0.0 1.1.2 1.0 1.0'.split()
for i,name in enumerate(names):
    if i in (0,9):
        category='User Interface' if i==0 else 'Gameplay'
        group=QTreeWidgetItem(tree,[category.upper()])
        group.setExpanded(True)
    item=QTreeWidgetItem(group,[name,'',category,versions[i],str(501+i)])
    item.setCheckState(0,Qt.Unchecked if i in (4,12,15) else Qt.Checked)
    if i==2: tree.setCurrentItem(item)
tabs=QTabWidget()
grid.addWidget(tabs,1,1)
for t in ['Plugins','Data','Saves','Archives']: tabs.addTab(QWidget(),t)
page=QWidget()
tabs.addTab(page,'Downloads')
tabs.setCurrentWidget(page)
layout=QVBoxLayout(page)
layout.setContentsMargins(0,0,0,0)
downloads=QTreeWidget()
downloads.setHeaderLabels(['Name','Status','Size'])
downloads.setColumnWidth(0,257)
downloads.setColumnWidth(1,116)
downloads.setRootIsDecorated(False)
downloads.setAlternatingRowColors(True)
layout.addWidget(downloads)
for i in [2,1,9,10,6,16]:
    QTreeWidgetItem(downloads,[names[i]+'.zip','Installed',str(4+i)+' MB'])
progress=QProgressBar()
progress.setTextVisible(False)
progress.setValue(68)
progress.setFixedHeight(18)
caption=QLabel('  Artifact Visibility.zip     /     68%')
for widget in (caption,progress):
    layout.addWidget(widget)
    widget.hide()
layout.addWidget(QCheckBox('Show hidden files'))
w.statusBar().addPermanentWidget(QLabel('Mod Organizer   2.5.2'))
w.show()
app.processEvents()
tree.setFocus()
def capture():
    app.processEvents()
    return w.grab()
plain=capture()
if os.environ.get('PDA_HEADER_TEST'):
    plain.copy(0,0,1280,155).save(os.environ['PDA_HEADER_TEST'])
    raise SystemExit
assert plain.width()==1280
assert tree.header().fontMetrics().horizontalAdvance('Conflicts') + 5 <= tree.columnWidth(1)
assert plain.save(str(out/'main.png'))
for widget in (caption,progress): widget.show()
shot=capture()
menu=QMenu()
menu.addAction('Information').setShortcut('Ctrl+I')
menu.addAction('Open in Explorer')
menu.addSeparator()
check=menu.addAction('Enabled')
check.setCheckable(True)
check.setChecked(True)
menu.addAction('Rename mod').setShortcut('F2')
menu.addAction('Remove mod')
menu.ensurePolished()
menu.resize(menu.sizeHint())
menu.setActiveAction(menu.actions()[1])
tip=QLabel('Show downloaded files hidden from the list')
tip.setWindowFlags(Qt.ToolTip)
tip.setStyleSheet(style.replace('QToolTip','QLabel'))
tip.ensurePolished()
tip.adjustSize()
painter=QPainter(shot)
painter.drawPixmap(270,215,menu.grab())
painter.drawPixmap(830,537,tip.grab())
painter.end()
shot.save(str(out/'details.png'))
w.resize(960,520)
compact=capture()
compact.save(str(out/'compact.png'))
assert tree.verticalScrollBar().isVisible()
assert tree.horizontalScrollBar().isVisible()
print(qVersion(),plain.size(),menu.size(),tip.size())
