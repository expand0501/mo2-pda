"""Offscreen real Qt conflict views, with a minimal simulated MO2 host."""
from pathlib import Path
from types import SimpleNamespace
import inspect
import os
import sys
os.environ['QT_QPA_PLATFORM'] = 'offscreen'
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'plugins'))
sys.modules['mobase'] = SimpleNamespace(IPlugin=object, VersionInfo=lambda *v:v,
                                       ReleaseType=SimpleNamespace(FINAL='final'))
from PyQt6.QtCore import QModelIndex, QSortFilterProxyModel, Qt
from PyQt6.QtGui import QStandardItem, QStandardItemModel
from PyQt6.QtWidgets import QApplication, QMainWindow, QTreeView
import DocumentConflictFilter as plugin

docs = ['readme', 'README.md', 'ReadMe_RU.txt', 'readme_en', 'readme_whatever',
        'readme_russian', 'readme_ru.xml', 'Docs/README_any.v2.xyz', 'readme_',
        'read me.txt', 'README-ru.rst', 'ReadMe (rus).pdf', r'optional\LICENSE',
        'Docs/LICENCE_en.TXT', 'License-MIT.md', 'LICENSE.txt', 'readme.ru.md',
        'gamedata/configs/.gitkeep', 'doc/manifesto.md', 'doc/changelog', 'doc/architecture.md',
        '.gitignore', '.gitattributes', '.editorconfig', 'CHANGELOG.txt', 'Credits', 'docs/anything.md']
real = ['license.script', 'readme.dds', 'license_key.ltx',
        'readme_assets/foo.txt','readmeFirst.script','docs/MyReadme.txt',
        'configs/test.ltx', 'licenses.txt', 'changelog.ltx', 'history.script', 'notes.xml', 'architecture.dds', 'doc/x.script', 'readme.txt.mohidden']
assert all(plugin.is_document(p) for p in docs)
assert not any(plugin.is_document(p) for p in real)
app=QApplication([])
window=QMainWindow()
enabled=True
host=SimpleNamespace(isPluginEnabled=lambda name:enabled,
                     onUserInterfaceInitialized=lambda cb:cb(window))
obj=plugin.createPlugin()
assert obj.init(host)
assert obj.version()==(1,0,7,'final')
for name,col in [('overwriteTree',0),('overwrittenTree',0),('conflictsAdvancedList',1),('dataTree',0)]:
    view=QTreeView()
    view.setObjectName(name)
    source=QStandardItemModel(view)
    proxy=QSortFilterProxyModel(view)
    proxy.setSourceModel(source)
    proxy.setFilterKeyColumn(col)
    view.setModel(proxy)
    def add(p):
        items=[QStandardItem('README') for _ in range(3)]
        items[col]=QStandardItem(p)
        source.appendRow(items)
    def visible():
        for _ in range(3):
            app.processEvents()
        return sorted(proxy.index(i,col).data() for i in range(proxy.rowCount())
                      if not view.isRowHidden(i,QModelIndex()))
    for p in docs+real:
        add(p)
    view.show()
    expected=sorted(real if name!='dataTree' else docs+real)
    assert visible()==expected, (name, visible())
    source.insertRow(0, [QStandardItem("new.script") for _ in range(3)])
    assert visible()==sorted(expected+["new.script"])
    source.removeRow(0)
    assert visible()==expected
    proxy.sort(col,Qt.SortOrder.DescendingOrder)
    assert visible()==expected
    proxy.setFilterFixedString('readme')
    assert visible()==sorted(p for p in expected if 'readme' in p)
    proxy.setFilterFixedString('')
    assert visible()==expected
    source.clear()
    add('readme_en')
    add('gamedata/test.script')
    assert visible()==(['gamedata/test.script'] if name!='dataTree' else ['gamedata/test.script','readme_en'])
    enabled=False
    view.hide()
    view.show()
    assert visible()==['gamedata/test.script','readme_en']
    enabled=True
    view.close()
print('PASS document patterns, general and advanced conflicts, unrelated view, sort, search, reset, disable')

from PyQt6.QtWidgets import QStyledItemDelegate, QAbstractItemView
from PyQt6.QtGui import QPixmap, QPixmapCache, QColor
from PyQt6.QtCore import QItemSelectionModel
from PyQt6.QtTest import QTest

class Profile:
    def __init__(self):
        self.hooks={}
        self.files={}
        self.order=['A','B','C','D','E','F']
        self.active=True
        self.refresh=None
        self.read=[]
    def isPluginEnabled(self, name): return self.active
    def onUserInterfaceInitialized(self, cb): cb(main)
    def modList(self): return self
    def allModsByProfilePriority(self): return self.order
    def priority(self, name): return self.order.index(name)
    def onNextRefresh(self, cb, immediate):
        assert immediate is False and self.refresh is None
        self.refresh=cb
    def __getattr__(self, name):
        if name.startswith('on'):
            return lambda *args: self.hooks.update({name:args[-1]})
        raise AttributeError(name)
    def listDirectories(self, path):
        return {'':['Docs','gamedata'],'gamedata':['scripts']}.get(path,[])
    def findFileInfos(self, path, callback):
        self.read.append(path)
        for filename,origins,archive in self.files.get(path,[]):
            assert not callback(SimpleNamespace(filePath=filename,origins=origins,archive=archive))
    def f5(self):
        cb,self.refresh=self.refresh,None
        cb()
        app.processEvents()
        assert self.refresh is not None

class Native(QStyledItemDelegate):
    def paint(self,painter,opt,index):
        super().paint(painter,opt,index)
        painter.fillRect(opt.rect.adjusted(2,2,-2,-2), QColor('#901010'))

profile=Profile()
profile.files={'Docs':[('README_any', ['B','A'],''),('LICENSE.txt',['D','C'],'')],
               r'gamedata\scripts':[('ai.script',['D','C'],''),('unique.script',['C'],'')]}
main=QMainWindow()
tree=QTreeView(main)
tree.setObjectName('modList')
main.setCentralWidget(tree)
model=QStandardItemModel(0,11,app)
for name in profile.order:
    model.appendRow([QStandardItem(name)]+[QStandardItem('') for _ in range(10)])
tree.setModel(model)
tree.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
tree.setSelectionMode(QAbstractItemView.SelectionMode.ExtendedSelection)
tree.setRootIsDecorated(False)
native=Native(tree)
tree.setItemDelegate(native)
tree.setItemDelegateForColumn(1,Native(tree))
main.resize(560,260)
main.show()
app.processEvents()
addon=plugin.createPlugin()
assert addon.init(profile)
auto=addon.automatic
# MO2 selects the current onModStateChanged overload only for a one-argument callback.
params=list(inspect.signature(profile.hooks['onModStateChanged']).parameters.values())
assert [p.kind for p in params]==[inspect.Parameter.POSITIONAL_OR_KEYWORD],params
def settle():
    for _ in range(30):
        if not auto.timer.isActive(): break
        auto.timer.stop()
        auto.step()
    app.processEvents()
    assert not auto.timer.isActive() and auto.pending is None
def select(*names):
    sel=tree.selectionModel()
    sel.clearSelection()
    for n in names:
        sel.select(model.index(profile.order.index(n),0),
                   QItemSelectionModel.SelectionFlag.Rows|QItemSelectionModel.SelectionFlag.Select)
    app.processEvents()
def pixel(row,col,x):
    r=tree.visualRect(model.index(row,col))
    return tree.viewport().grab().toImage().pixelColor(r.left()+x,r.center().y()).name()
settle()
assert auto.flags=={'A':None,'B':None,'C':'overwritten','D':'overwrite'},auto.flags
select('A')
assert auto.suppressed=={'B'}
assert pixel(1,0,28)!='#901010' and pixel(1,1,8)!='#901010'
assert pixel(4,0,28)=='#901010'
select('C')
assert not auto.suppressed and pixel(3,0,28)=='#901010'
for flag in ('overwrite','overwritten','mixed','redundant'):
    pix=QPixmap(16,16)
    pix.fill(QColor('#81bd91'))
    for size in range(1,17):
        QPixmapCache.insert(f':/MO/gui/emblem_conflict_{flag}_{size}',pix)
assert pixel(3,1,8)=='#81bd91'
profile.files['']=[('real.ltx',['B','A'],''),('other.ltx',['C','B'],'')]
profile.f5()
settle()
assert auto.flags['A']=='redundant' and auto.flags['B']=='mixed',auto.flags
select('A')
assert not auto.suppressed
profile.files['']=[('real.ltx',['C','B','A'],'')]
for event in ('onModMoved','onModStateChanged','onModRemoved','onModInstalled','onProfileChanged'):
    profile.hooks[event](None)
settle()
assert auto.flags['A']=='redundant' and auto.flags['B']=='redundant'
profile.files['']=[('other.ltx',['C','B'],'')]
profile.f5()
settle()
select('A','C')
assert 'B' not in auto.suppressed
select('A')
assert 'B' in auto.suppressed
profile.files['']=[('archive.ltx',['B','A'],'assets.bsa')]
profile.hooks['onModInstalled'](None)
settle()
assert 'B' not in auto.flags and 'A' not in auto.flags
profile.active=False
profile.hooks['onPluginDisabled']()
settle()
assert not auto.flags and not auto.suppressed
profile.active=True
profile.files['']=[]
profile.hooks['onPluginEnabled']()
from unittest.mock import patch
with patch.object(plugin,'monotonic',side_effect=[0,1]):
    auto.timer.stop()
    auto.step()
assert auto.pending is not None and not auto.flags
profile.f5()
assert auto.pending is None
settle()
assert auto.flags['B'] is None
reads=len(profile.read)
QTest.qWait(350)
assert len(profile.read)==reads
print('PASS startup, rendered icons and highlights, mixed/three-way, F5, multi-selection, mod events, archive fallback, disable, cancellation, idle')

import PDAColumnIcons as pda
folder=Path(__file__).resolve().parents[1]/'stylesheets'/'PDA-Expand'
for first in (True,False):
    profile=Profile()
    profile.files={'':[('readme_ru',['A','B'],''),('license.txt',['A','C'],''),
                       ('real.script',['A','C'],'')]}
    main=QMainWindow()
    tree=QTreeView(main)
    tree.setObjectName('modList')
    main.setCentralWidget(tree)
    tree.setModel(model)
    tree.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
    tree.setRootIsDecorated(False)
    tree.setItemDelegate(Native(tree))
    tree.setItemDelegateForColumn(1,Native(tree))
    main.resize(560,260)
    main.show()
    app.processEvents()
    panel=pda.PanelStyle(main)
    if first:
        panel.attach(folder)
    addon=plugin.createPlugin()
    addon.init(profile)
    auto=addon.automatic
    if not first:
        panel.attach(folder)
    icons=pda.ColumnIcons(folder)
    icons.sync(True)
    QTest.qWait(450)
    assert auto.flags=={'A':'overwrite','B':None,'C':'redundant'},auto.flags
    select('A')
    assert pixel(1,0,28)!='#901010' and pixel(2,0,28)=='#901010'
    assert pixel(1,1,8)!='#901010'
    panel.detach()
    icons.sync(False)
    assert pixel(1,0,28)!='#901010'
    main.close()
print('PASS real Qt timer, PDA plugin loading before and after conflict filter, theme detach')

from PyQt6.QtWidgets import QLCDNumber, QTreeWidget, QTreeWidgetItem, QRadioButton, QToolTip
from PyQt6.QtGui import QHelpEvent
from PyQt6.QtCore import QEvent
profile=Profile()
profile.files={'':[('README_RU',['A','B'],''),('LICENSE',['C','D'],''),
                   ('level.ltx',['D','C'],''),('real.ltx',['E','F'],'')]}
main=QMainWindow()
tree=QTreeView(main)
tree.setObjectName('modList')
main.setCentralWidget(tree)
model=QStandardItemModel(0,11,tree)
def record(name):
    return [QStandardItem(name)]+[QStandardItem('') for _ in range(10)]
for label,members in [('Docs','B'),('Real','CEF')]:
    group=record(label)
    model.appendRow(group)
    for child in members:
        group[0].appendRow(record(child))
model.appendRow(record('A'))
model.appendRow(record('D'))
for i in range(30):
    model.appendRow(record('Others '+str(i)))
tree.setModel(model)
tree.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
tree.setItemDelegate(Native(tree))
tree.setItemDelegateForColumn(1,Native(tree))
filters=QTreeWidget(main)
filters.setObjectName('filters')
filters.hide()
either=QRadioButton(main)
either.setObjectName('filtersOr')
either.hide()
conf=QTreeWidgetItem(filters,['','<Conflicted>'])
conf.setData(0,256,10003)
conf.setData(0,258,0)
main.resize(560,260)
main.show()
app.processEvents()
addon=plugin.createPlugin()
addon.init(profile)
auto=addon.automatic
settle()
docs_group=model.index(0,0)
real_group=model.index(1,0)
assert auto.ui.symbols(docs_group)==()
assert set(auto.ui.symbols(real_group))=={'overwrite','redundant'}
tree.setCurrentIndex(model.index(2,0))
app.processEvents()
assert auto.ui.muted(docs_group)
assert auto.ui.cover.isVisible() and auto.ui.cover.remove==[0]
bar=tree.verticalScrollBar()
# Inject two harmless colored test marks at the positions MO2 would use.
from PyQt6.QtWidgets import QStyleOptionSlider, QStyle
from PyQt6.QtGui import QPainter
from PyQt6.QtCore import QRect
cover=auto.ui.cover
opt=QStyleOptionSlider()
opt.initFrom(bar)
opt.orientation=bar.orientation()
opt.minimum,opt.maximum=bar.minimum(),bar.maximum()
opt.pageStep=bar.pageStep()
track=bar.style().subControlRect(QStyle.ComplexControl.CC_ScrollBar,opt,
                                QStyle.SubControl.SC_ScrollBarGroove,bar)
def sample(row):
    return track.center().x(),track.top()+3+int(row*(track.height()-3)/cover.count-2)+1
pix=QPixmap(bar.size())
pix.fill(QColor('#ff0000'))
cover.render(pix)
assert pix.toImage().pixelColor(*sample(0)).name()!='#ff0000'
assert pix.toImage().pixelColor(*sample(3)).name()=='#ff0000'
cover.mark(300,[0],[1])
pix.fill(QColor('#ff0000'))
cover.render(pix)
assert pix.toImage().pixelColor(*sample(1)).name()=='#ff0000'
auto.ui.update_selection()
bar.setValue(1)
app.processEvents()
assert not bar.grab().isNull()
bar.setValue(0)
tree.expand(docs_group)
app.processEvents()
assert auto.ui.symbols(docs_group) is None and auto.ui.cover.remove==[1]
tree.collapse(docs_group)
app.processEvents()
assert auto.ui.cover.remove==[0]
tree.setCurrentIndex(model.index(3,0))
app.processEvents()
assert not auto.ui.muted(real_group)
pos=tree.visualRect(model.index(1,1)).center()
with patch.object(QToolTip,'showText') as tip:
    ev=QHelpEvent(QEvent.Type.ToolTip,pos,tree.viewport().mapToGlobal(pos))
    assert auto.ui.eventFilter(tree.viewport(),ev)
    assert 'Redundant' in tip.call_args.args[1]
conf.setData(0,258,1)
app.processEvents()
assert tree.isRowHidden(2,QModelIndex()) and tree.isRowHidden(0,docs_group)
assert not tree.isRowHidden(0,real_group)
assert tree.isRowHidden(0,QModelIndex()) and not tree.isRowHidden(1,QModelIndex())
extra=QTreeWidgetItem(filters,['','<Active>'])
extra.setData(0,256,10000)
extra.setData(0,258,1)
either.setChecked(True)
app.processEvents()
assert not tree.isRowHidden(2,QModelIndex())
either.setChecked(False)
app.processEvents()
assert tree.isRowHidden(2,QModelIndex())
conf.setData(0,258,0)
app.processEvents()
assert not tree.isRowHidden(2,QModelIndex()) and not tree.isRowHidden(0,docs_group)
for stem in ('overwrite','overwritten'):
    dialog=QMainWindow()
    count=QLCDNumber(dialog)
    count.setObjectName(stem+'Count')
    count.setToolTip('original')
    table=QTreeView(dialog)
    dialog.setCentralWidget(table)
    table.setObjectName(stem+'Tree')
    base=QStandardItemModel(table)
    for path in ('README.md','LICENSE','real.script','other.script'):
        base.appendRow(QStandardItem(path))
    proxy=QSortFilterProxyModel(table)
    proxy.setSourceModel(base)
    table.setModel(proxy)
    dialog.show()
    app.processEvents()
    app.processEvents()
    assert count.intValue()==2 and 'Excluded 2' in count.toolTip()
    proxy.setFilterFixedString('real')
    app.processEvents()
    assert count.intValue()==2
    profile.active=False
    table.findChild(plugin.ConflictRows).apply()
    assert count.intValue()==4 and count.toolTip()=='original'
    profile.active=True
    dialog.close()
print('PASS collapsed summaries, highlights, scrollbar geometry, tooltip, Conflicted, LCD totals through search and disable')
