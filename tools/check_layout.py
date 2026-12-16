"""Reproduce MO2's two-pane layout and check the toolbar and tab geometry."""
import os
from pathlib import Path
os.environ['QT_QPA_PLATFORM']='offscreen'
from PySide6.QtCore import QSize,Qt
from PySide6.QtWidgets import (QApplication,QMainWindow,QToolButton,QSplitter,
    QWidget,QVBoxLayout,QHBoxLayout,QLabel,QLCDNumber,QTreeWidget,QTreeWidgetItem,
    QTabWidget,QFrame,QComboBox,QPushButton)
from PySide6.QtGui import QFontDatabase
root=Path(__file__).resolve().parents[1]
os.chdir(root/'stylesheets')
app=QApplication([])
app.setStyle('Fusion')
for name in ['bahnschrift','segoeui']:
    QFontDatabase.addApplicationFont(str(Path(os.environ['WINDIR'])/'Fonts'/(name+'.ttf')))
css=Path('PDA by Expand.qss').read_text(encoding='utf-8-sig')
app.setStyleSheet(css)
w=QMainWindow()
bar=w.addToolBar('Tools')
bar.setObjectName('toolBar')
bar.setIconSize(QSize(42,36))
for name in ['actionInstallMod','actionNexus','actionAdd_Profile','action_Refresh','actionModify_Executables','actionTool','actionSettings']:
    dummy=QToolButton()
    dummy.setObjectName(name)
    app.style().polish(dummy)
    action=bar.addAction(dummy.icon(),name)
    if name=='actionTool':
        from PySide6.QtWidgets import QMenu
        btn=bar.widgetForAction(action)
        btn.setMenu(QMenu(btn))
        btn.setPopupMode(QToolButton.MenuButtonPopup)
from PySide6.QtGui import QPainter,QIcon,QColor
spacer=QWidget()
from PySide6.QtWidgets import QSizePolicy
spacer.setSizePolicy(QSizePolicy.Expanding,QSizePolicy.Preferred)
bar.addWidget(spacer)
bar.addSeparator()
for name in ['actionEndorseMO','actionNotifications','actionUpdate','actionHelp']:
    icon=QIcon('PDA-Expand/'+name+'.png')
    if name=='actionNotifications':
        # Simulate the bottom-right badge applied by MO2.
        pix=icon.pixmap(64,64)
        p=QPainter(pix)
        p.setBrush(QColor('#efc14b'))
        p.drawEllipse(32,32,31,31)
        f=p.font()
        f.setPixelSize(23)
        p.setFont(f)
        p.drawText(41,56,'1')
        p.end()
        icon=QIcon(pix)
    action=bar.addAction(icon,name)
    if name in ('actionEndorseMO','actionHelp'):
        btn=bar.widgetForAction(action)
        btn.setMenu(QMenu(btn))
        btn.setPopupMode(QToolButton.MenuButtonPopup)
split=QSplitter()
split.setObjectName('splitter')
w.setCentralWidget(split)
left,right=QWidget(),QWidget()
split.addWidget(left)
split.addWidget(right)
a,b=QVBoxLayout(left),QVBoxLayout(right)
for col in (a,b):
    col.setSpacing(2)
    col.setContentsMargins(0,0,0,0)
top=QHBoxLayout()
top.addStretch()
from PySide6.QtWidgets import QMenu
from PySide6.QtGui import QIcon
from toolbar import controls
buttons_test=[]
for i,name in enumerate(controls[:4]):
    btn=QPushButton()
    btn.setObjectName(name)
    if i<2: btn.setMenu(QMenu(btn))
    top.addWidget(btn)
    buttons_test.append(btn)
top.addWidget(QLabel('Active:'))
lcd=QLCDNumber(4)
lcd.display(788)
lcd.setObjectName('activeModsCounter')
lcd.setFixedWidth(64)
top.addWidget(lcd)
a.addLayout(top)
tree=QTreeWidget()
tree.setHeaderLabels(['Mod Name','Priority','Notes'])
tree.setRootIsDecorated(False)
from PySide6.QtWidgets import QCheckBox, QLineEdit, QSizePolicy
tree.setObjectName('modList')
tree.setColumnWidth(0,256)
tree.setColumnWidth(1,70)
names=['Campfire Expanded','Revival System','SoC Style PDA','Compact Magazine Icons','Quest Item Tooltip','Pickup Dot Hint','PDA Notification Sounds','Furniture Debloat','Dialog Greetings','Artifact Visibility','Technician Repairs']
for n in range(25):
    item=QTreeWidgetItem(tree,[names[n%len(names)],str(701+n),''])
    item.setCheckState(0,Qt.Unchecked if n in (2,8) else Qt.Checked)
tree.setAlternatingRowColors(True)
def button(name,text=''):
    btn=QPushButton(text)
    btn.setObjectName(name)
    buttons_test.append(btn)
    return btn
def search(name):
    field=QLineEdit()
    field.setObjectName(name)
    field.setPlaceholderText('Filter')
    return field

a.addWidget(tree)
filters=QHBoxLayout()
filter_button=button('displayCategoriesBtn','»')
filter_button.setCheckable(True)
filters.addWidget(filter_button)
filters.addWidget(QLabel('Filter'))
filters.addStretch()
filters.addWidget(search('modFilterEdit'))
a.addLayout(filters)
frame=QFrame()
frame.setObjectName('startGroup')
row=QHBoxLayout(frame)
combo=QComboBox()
combo.setObjectName('executablesListBox')
combo.addItem('Anomaly QUARK')
row.addWidget(combo,1)
buttons=QVBoxLayout()
buttons.addWidget(button('startButton','Run'))
link=button('linkButton','Shortcut')
link.setMenu(QMenu(link))
buttons.addWidget(link)
row.addLayout(buttons)
b.addWidget(frame)
tabs=QTabWidget()
tabs.setObjectName('tabWidget')
for title in ['Data','Saves','Downloads']: tabs.addTab(QWidget(),title)
b.addWidget(tabs)
data=QVBoxLayout(tabs.widget(0))
data.setContentsMargins(5,5,5,1)
data.addWidget(button('dataTabRefresh','Refresh'),0,Qt.AlignLeft)
files=QTreeWidget()
files.setObjectName('dataTree')
files.setHeaderLabels(['Name','Mod'])
files.setColumnWidth(0,240)
files.setAlternatingRowColors(True)
for name in ['appdata','backup','bin','db','gamedata','logs','tools','userdata','xrEngine']:
    folder=QTreeWidgetItem(files,[name])
    folder.setIcon(0,QIcon('PDA-Expand/folder-open.png' if name=='bin' else 'PDA-Expand/folder.png'))
    if name=='bin':
        for f,k in [('AnomalyDX11.exe','application'),('ReShade.ini','config'),('tbb.dll','library'),('AnomalyDX11.pdb','document')]:
            QTreeWidgetItem(folder,[f]).setIcon(0,QIcon('PDA-Expand/'+k+'.png'))
        folder.setExpanded(True)
    elif name!='backup':
        QTreeWidgetItem(folder,['...'])
data.addWidget(files)
options=QHBoxLayout()
for name,title in [('dataTabShowOnlyConflicts','Conflicts only'),('dataTabShowFromArchives','Archives')]:
    c=QCheckBox(title)
    c.setObjectName(name)
    c.setSizePolicy(QSizePolicy.Maximum,QSizePolicy.Fixed)
    options.addWidget(c)
options.addWidget(search('dataTabFilter'),1)
data.addLayout(options)
split.setSizes([518,480])
w.resize(1000,464)
w.show()
app.processEvents()
def capture():
    app.processEvents()
    gap=tabs.tabBar().mapTo(w,tabs.tabBar().rect().topLeft()).x()-tree.mapTo(w,tree.rect().topRight()).x()-1
    print('Toolbar height',bar.height(),'gap',gap,'handle',split.handle(1).width())
    return w.grab(),bar.height(),gap
for btn in buttons_test:
    if btn is filter_button: continue
    for mode,suffix in [(QIcon.Normal,''),(QIcon.Active,'-active')]:
        expected=QIcon(f'PDA-Expand/{btn.objectName()}{suffix}.png')
        assert not btn.icon().isNull()
        assert btn.icon().pixmap(16,16,mode).toImage()==expected.pixmap(16,16).toImage()
pic,h,gap=capture()
if 'PDA_BASELINE' in os.environ:
    pic.save(os.environ['PDA_BASELINE'])
else:
    pic.save(str(root/'docs/previews/layout.png'))
    pic.copy(518,110,482,198).save(str(root/'docs/previews/data-panel.png'))
    assert gap>=12 and h<=40 and bar.iconSize()==QSize(26,26)
    for arrow in ['«','»']:
        filter_button.setText(arrow)
        app.processEvents()
        assert filter_button.width() >= 16+filter_button.fontMetrics().horizontalAdvance(arrow)+12
    from PySide6.QtTest import QTest
    from PySide6.QtCore import QPoint
    handle=split.handle(1)
    start=handle.rect().center()
    before=split.sizes()[0]
    QTest.mousePress(handle,Qt.LeftButton,pos=start)
    QTest.mouseMove(handle,start+QPoint(25,0))
    QTest.mouseRelease(handle,Qt.LeftButton,pos=start)
    app.processEvents()
    assert split.sizes()[0]!=before
    w.resize(580,260)
    assert capture()[2]>=12

    # MO2 nests the Filters sidebar and the main splitter.
    from PySide6.QtWidgets import QGroupBox, QLineEdit
    sidebar=QSplitter(Qt.Horizontal)
    sidebar.setObjectName('categoriesSplitter')
    box=QGroupBox('Filters')
    box.setObjectName('categoriesGroup')
    sidebar.addWidget(box)
    stack=QVBoxLayout(box)
    pair=QHBoxLayout()
    stack.addLayout(pair)
    clear=QPushButton('Clear')
    edit=QPushButton('Edit...')
    for btn,name in ((clear,'filtersClear'),(edit,'filtersEdit')):
        btn.setObjectName(name)
        pair.addWidget(btn)
    holder=QWidget()
    sidebar.addWidget(holder)
    inputs=QVBoxLayout(holder)
    for name in ('modFilterEdit','dataTabFilter','espFilterEdit','downloadFilterEdit'):
        search=QLineEdit()
        search.setObjectName(name)
        inputs.addWidget(search)
    sidebar.show()
    app.processEvents()
    assert clear.height()==edit.height()==26
    for search in holder.findChildren(QLineEdit):
        img=search.grab().toImage()
        assert img.pixelColor(img.width()//2,0).name() in ('#494c50','#b7a75e')
    handle=sidebar.handle(1)
    assert handle.width()>0 and handle.grab().toImage().pixelColor(1,10).name()=='#19191b'
    print('PASS filter button heights, four top borders, invisible resize handle')
