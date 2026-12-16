"""Exercise the real PyQt6 cache in isolation. Only the MO2 host is simulated."""
import os
import sys
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

os.environ['QT_QPA_PLATFORM']='offscreen'
from PyQt6.QtWidgets import QApplication, QMainWindow, QTreeView
from PyQt6.QtGui import QPixmapCache, QPixmap, QColor
from PyQt6.QtCore import QUrl, QT_VERSION_STR

root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'plugins'))
sys.modules['mobase']=SimpleNamespace(IPlugin=object,ReleaseType=SimpleNamespace(FINAL='final'),VersionInfo=lambda *v:v)
import PDAColumnIcons as plugin

app=QApplication([])
win=QMainWindow()
from PyQt6.QtWidgets import QItemDelegate, QLCDNumber, QTreeWidget, QTreeWidgetItem
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QBrush, QFont, QFontDatabase
for fontfile in ('bahnschrift.ttf','segoeui.ttf','consola.ttf'):
    QFontDatabase.addApplicationFont(str(Path(os.environ['WINDIR'])/'Fonts'/fontfile))
tree=QTreeWidget(win)
tree.setColumnCount(11)
tree.setRootIsDecorated(False)
tree.setHeaderLabels(['Mod Name']+['']*6+['Version']+['']*3)
tree.setAlternatingRowColors(True)
for col in range(11):
    if col not in (0,7): tree.hideColumn(col)
tree.setColumnWidth(0,326)
native_version=QItemDelegate(tree)
tree.setItemDelegateForColumn(7,native_version)
lcd=QLCDNumber(win)
lcd.setObjectName('activeModsCounter')
lcd.display(1088)
lcd.resize(64,26)
win.statusBar().addPermanentWidget(lcd)
win.resize(530,250)
tree.setObjectName('modList')
win.setCentralWidget(tree)
from PyQt6.QtWidgets import QLabel, QCheckBox, QStyleOptionViewItem, QTreeWidget, QTreeWidgetItem
from PyQt6.QtGui import QIcon
from PyQt6.QtWidgets import QPushButton
clear=QPushButton(win)
clear.setObjectName('clearFiltersButton')
clear.setStyleSheet('border: 1px solid red;')
clear.hide()
api=QLabel(win)
api.setObjectName('apistats')
normal='QLabel {color: white; background-color: darkgreen;}'
api.setStyleSheet(normal)
check=QCheckBox(win)
check.setObjectName('dataTabShowOnlyConflicts')
before=check.sizePolicy()
data=QTreeWidget(win)
data.setColumnCount(2)
data.setObjectName('dataTree')
log=QTreeWidget(win)
log.setColumnCount(3)
log.setObjectName('logList')
testicon=QPixmap(16,16)
testicon.fill(QColor('blue'))
for view,column in [(data,0),(log,1)]:
    item=QTreeWidgetItem(view,['Folder','Log','Message'])
    from PyQt6.QtWidgets import QFileIconProvider
    item.setIcon(column,QIcon(testicon) if view is log else QFileIconProvider().icon(QFileIconProvider.IconType.Folder))
    QTreeWidgetItem(item,['child'])

host=SimpleNamespace(onUserInterfaceInitialized=lambda fn:fn(win),isPluginEnabled=lambda name:True)
qss=root/'stylesheets/PDA by Expand.qss'
app.setStyleSheet(QUrl.fromLocalFile(str(qss)).toString())
key=':/MO/gui/emblem_conflict_mixed_16'
native=QPixmap(16,16)
native.fill(QColor('red'))
QPixmapCache.insert(key,native)
# Simulate only the built-in image resources missing from the standalone Qt host.
severity = ['debug','information','warning','problem']
resources = {}
for name,color in zip(severity,['blue','pink','orange','red']):
    pix = QPixmap(16,16)
    pix.fill(QColor(color))
    resources[':/MO/gui/'+name] = QIcon(pix)
for kind_name,colour in [('version_date','lime'),('update_available','magenta')]:
    pix=QPixmap(16,16)
    pix.fill(QColor(colour))
    resources[':/MO/gui/'+kind_name]=QIcon(pix)
for i,name in enumerate(['PDA Notification Sounds','New Mods','Campfire Expanded','SoC Style PDA','Overwrite']):
    row=QTreeWidgetItem(tree,[name])
    if i in (1,4):
        row.setTextAlignment(0,Qt.AlignmentFlag.AlignCenter)
        if i==4: row.setForeground(0,QBrush(QColor(Qt.GlobalColor.darkRed)))
        else:
            font=QFont('Bahnschrift')
            font.setBold(True)
            font.setItalic(True)
            row.setFont(0,font)
            row.setBackground(0,QBrush(QColor('#304040')))
    else:
        row.setCheckState(0,Qt.CheckState.Unchecked if i==2 else Qt.CheckState.Checked)
        row.setText(7,'16-Dec-26')
        row.setTextAlignment(7,Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        if i==3: row.setForeground(7,QBrush(QColor('#ff0000')))
        row.setIcon(7,resources[':/MO/gui/'+('version_date' if i!=3 else 'update_available')])
def resource_icon(path):
    if path in resources:
        return resources[path]
    return QIcon(path)
with patch.object(plugin,'native_icon',resource_icon), patch.object(QApplication,'applicationDirPath',return_value=str(root)):
    obj=plugin.createPlugin()
    assert obj.init(host) and obj.timer.isActive()
    assert obj.version()==(1,0,0,'final')
    assert not obj.panel_failed and len(obj.panels.delegates)==3
    assert '#827749' in clear.styleSheet()
    assert len(obj.panels.cells)==2
    from PyQt6.QtGui import QPalette
    for source,target in [('#ff0000','#ec9486'),('#008000','#a4b99b'),('#448899','#448899')]:
        data.topLevelItem(0).setForeground(1,QBrush(QColor(source)))
        opt=QStyleOptionViewItem()
        data.itemDelegateForColumn(1).initStyleOption(opt,data.model().index(0,1))
        assert opt.palette.color(QPalette.ColorRole.Text).name()==target
    tree.topLevelItem(2).setForeground(7,QBrush(QColor('#008000')))
    win.statusBar().setSizeGripEnabled(False)
    tree.header().setVisible(True)
    for child in (data,log,api,check):
        child.hide()
    win.show()
    app.processEvents()
    tree.setCurrentItem(tree.topLevelItem(0))
    app.processEvents()
    capture=win.grab()
    frame=capture.toImage()
    assert not any(frame.pixelColor(x,y).name() in ('#00ff00','#ff00ff')
                   for x in range(330,370) for y in range(30,150))
    assert any(frame.pixelColor(x,y).name()=='#ec9486' for x in range(100,230) for y in range(120,175))
    assert any(frame.pixelColor(x,y).name()=='#ec9486' for x in range(430,516) for y in range(100,140))
    cells=tree.viewport().grab().toImage()
    for i in (0,3):
        y=tree.visualItemRect(tree.topLevelItem(i)).top()+2
        assert cells.pixelColor(cells.width()-1,y)==cells.pixelColor(360,y)
    def check_accent(selected, previous):
        tree.setCurrentItem(selected)
        app.processEvents()
        img=tree.viewport().grab().toImage()
        for item,expected in [(selected,[0,1]), (previous,[])]:
            y=tree.visualItemRect(item).top()+3
            assert [x for x in range(72) if img.pixelColor(x,y).name()=='#e0ca60']==expected
    flat=tree.topLevelItem(0)
    group=tree.topLevelItem(1)
    child=QTreeWidgetItem(group,['Grouped mod'])
    child.setCheckState(0,Qt.CheckState.Checked)
    group.setExpanded(True)
    for indent in (False,True):
        tree.setRootIsDecorated(indent)
        check_accent(child,flat)
        check_accent(flat,child)
    tree.setRootIsDecorated(False)
    group.takeChild(0)
    def check_rules():
        app.processEvents()
        layer=obj.panels.rules
        assert layer.isVisible() and layer.geometry()==tree.viewport().rect(), (layer.geometry(),tree.viewport().rect())
        assert layer.testAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        band=tree.visualItemRect(tree.topLevelItem(1))
        visible=tree.viewport().grab().toImage()
        layer.hide()
        base=tree.viewport().grab().toImage()
        layer.show()
        for x in (3,base.width()-4):
            for y in (band.top(),band.bottom()):
                assert visible.pixel(x,y)!=base.pixel(x,y), (x,y,band)
            assert visible.pixel(x,band.top()+3)==base.pixel(x,band.top()+3)
    check_rules()
    assert capture.save(str(root/'docs/previews/mod-cells.png'))
    assert not any(cell.failed for _,_,cell in obj.panels.cells)
    assert lcd.intValue()==1088
    assert tree.topLevelItem(4).foreground(0).color()==QColor(Qt.GlobalColor.darkRed)
    assert tree.topLevelItem(1).background(0).color()==QColor('#304040')
    for i in range(24):
        QTreeWidgetItem(tree,['Scrolling test'])
    win.resize(460,205)
    app.processEvents()
    tree.verticalScrollBar().setValue(1)
    check_rules()
    tree.setColumnWidth(0,600)
    app.processEvents()
    tree.horizontalScrollBar().setValue(tree.horizontalScrollBar().maximum())
    check_rules()
    tree.verticalScrollBar().setValue(0)
    check_rules()
    win.hide()
    from PyQt6.QtWidgets import QFileIconProvider
    directory=QFileIconProvider().icon(QFileIconProvider.IconType.Folder)
    data.topLevelItem(0).setIcon(0,directory)
    for view,column in [(data,0),(log,1)]:
        delegate=view.itemDelegateForColumn(column)
        opt=QStyleOptionViewItem()
        delegate.initStyleOption(opt,view.model().index(0,column))
        assert not opt.icon.isNull() and opt.icon.pixmap(16,16).toImage()!=testicon.toImage()
    data_delegate=data.itemDelegateForColumn(0)
    def verify_data(item, name):
        opt=QStyleOptionViewItem()
        data_delegate.initStyleOption(opt,data.indexFromItem(item))
        want=QIcon(str(root/'stylesheets/PDA-Expand'/(name+'.png')))
        assert not want.isNull() and not data_delegate.failed
        assert opt.icon.pixmap(16,16).toImage()==want.pixmap(16,16).toImage(),name
    parent=data.topLevelItem(0)
    parent.setIcon(0,directory)
    verify_data(parent,'folder')
    parent.setExpanded(True)
    verify_data(parent,'folder-open')
    empty=QTreeWidgetItem(data,['backup'])
    empty.setIcon(0,directory)
    assert not directory.isNull()
    verify_data(empty,'folder')
    for filename,kind in [('fx.script','script'),('Settings.INI','config'),('foo.ltx','config'),
                          ('test.xml','xml'),('image.DDS','image'),('a.ogg','sound'),
                          ('pda.omf','mesh'),('ui.dll','library'),('x.exe','application'),
                          ('ui.db10','archive'),('x.zip','archive'),('README','document'),
                          ('foo.exe.lnk','document'),('x.bin','document')]:
        entry=QTreeWidgetItem(data,[filename])
        entry.setIcon(0,QIcon(testicon))
        verify_data(entry,kind)
    assert len(delegate.matches)==4
    log.clear()
    for i,name in enumerate(severity):
        item=QTreeWidgetItem(log,['06:54:%02d'%i,'',('Error' if name=='problem' else name.capitalize())])
        item.setIcon(1,resources[':/MO/gui/'+name])
        opt=QStyleOptionViewItem()
        delegate.initStyleOption(opt,log.model().index(i,1))
        expected=QIcon(str(root/'stylesheets/PDA-Expand'/(name+'.png')))
        assert opt.icon.pixmap(16,16).toImage()==expected.pixmap(16,16).toImage()
    assert '#27352c' in api.styleSheet()
    from PyQt6.QtWidgets import QWidget,QVBoxLayout
    from PyQt6.QtGui import QFontDatabase
    for name in ['bahnschrift','segoeui']:
        QFontDatabase.addApplicationFont(str(Path(os.environ['WINDIR'])/'Fonts'/(name+'.ttf')))
    example=QWidget()
    example.resize(480,184)
    box=QVBoxLayout(example)
    log.setRootIsDecorated(False)
    log.setHeaderHidden(True)
    log.setAlternatingRowColors(True)
    log.setColumnWidth(0,78)
    log.header().setMinimumSectionSize(20)
    log.setColumnWidth(1,26)
    log.show()
    api.show()
    box.addWidget(log)
    api.setText('API: Queued: 0 | Daily: 2000 | Hourly: 2000')
    box.addWidget(api)
    example.show()
    app.processEvents()
    assert example.grab().save(str(root/'docs/previews/log.png'))
    example.hide()
    for level,color in [('darkred','#482627'),('rgb(226, 192, 0)','#453b20'),('darkgreen','#27352c')]:
        api.setStyleSheet(normal.replace('darkgreen',level))
        obj.refresh()
        assert color in api.styleSheet()
    assert len(obj.icons.pixels)==23*16
    def verify():
        for k,v in obj.icons.pixels.items():
            found=QPixmapCache.find(k)
            assert found and found.cacheKey()==v.cacheKey(),k
            assert found.width()==int(k.split('_')[-1])
    verify()
    assert not obj.icons.sync(True)
    QPixmapCache.remove(key)
    obj.refresh()
    verify()
    QPixmapCache.insert(key,native)
    obj.refresh()
    verify()
    QPixmapCache.insert(key,native)
    app.setStyleSheet('')
    obj.refresh()
    assert not obj.panel_failed
    assert tree.itemDelegateForColumn(7) is native_version and tree.itemDelegateForColumn(0) is None
    assert api.styleSheet()==normal and check.sizePolicy()==before
    assert data.itemDelegateForColumn(0) is None and log.itemDelegateForColumn(1) is None
    assert QPixmapCache.find(key).cacheKey()==native.cacheKey()
    assert QPixmapCache.find(':/MO/gui/content/script_16') is None
    app.setStyleSheet(QUrl.fromLocalFile(str(qss.with_name('PDA by Expand - Zone.qss'))).toString())
    obj.refresh()
    verify()
    assert obj.panels.readout is not None
    app.setStyleSheet(qss.read_text(encoding='utf-8-sig'))
    obj.refresh()
    verify()
    host.isPluginEnabled=lambda name:False
    obj.refresh()
    assert QPixmapCache.find(key) is None
    obj.timer.stop()
print('PASS', QT_VERSION_STR, 'mod cells, counter, 4 log severities, 17 Data cases, API states, 23 icons x 16 sizes, native replacement, eviction, theme toggle, disable, foreign ownership')
