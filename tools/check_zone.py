"""Inspect both toolbar sets and the real plugin readout without a running MO2."""
import os,sys,re
from pathlib import Path
from types import SimpleNamespace
os.environ['QT_QPA_PLATFORM']='offscreen'
from PyQt6.QtCore import QSize,Qt
from PyQt6.QtWidgets import (QApplication,QMainWindow,QWidget,QLabel,QToolButton,
    QComboBox,QLCDNumber,QPushButton,QHBoxLayout,QMenu,QSizePolicy,QVBoxLayout)
from PyQt6.QtGui import QFontDatabase,QIcon,QPainter,QPixmap,QColor
from toolbar import actions,controls
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'plugins'))
sys.modules['mobase']=SimpleNamespace(IPlugin=object)
from PDAColumnIcons import ActiveReadout
os.chdir(root/'stylesheets')
app=QApplication([])
app.setStyle('Fusion')
for face in ['bahnschrift','segoeui','consolab','consola']:
    QFontDatabase.addApplicationFont(str(Path(os.environ['WINDIR'])/'Fonts'/(face+'.ttf')))
w=QMainWindow()
bar=w.addToolBar('Tools')
bar.setObjectName('toolBar')
bar.setIconSize(QSize(42,36))
buttons=[]
for i,name in enumerate(actions):
    if i==7:
        spacer=QWidget()
        spacer.setSizePolicy(QSizePolicy.Policy.Expanding,QSizePolicy.Policy.Preferred)
        bar.addWidget(spacer)
        bar.addSeparator()
    button=QToolButton()
    if i in [5,7,10]:
        button.setMenu(QMenu(button))
        button.setPopupMode(QToolButton.ToolButtonPopupMode.MenuButtonPopup)
    bar.addWidget(button)
    buttons.append(button)
center=QWidget()
w.setCentralWidget(center)
col=QVBoxLayout(center)
row=QHBoxLayout()
col.addLayout(row)
row.addWidget(QLabel('Profile'))
profile=QComboBox()
profile.setObjectName('profileBox')
profile.addItem('Claude Test')
row.addWidget(profile,1)
for i,name in enumerate(controls[:4]):
    button=QPushButton()
    button.setObjectName(name)
    if i<2: button.setMenu(QMenu(button))
    row.addWidget(button)
row.addWidget(QLabel('Active:'))
lcd=QLCDNumber(4)
lcd.setObjectName('activeModsCounter')
lcd.setFixedWidth(64)
lcd.setMinimumHeight(26)
lcd.display(788)
row.addWidget(lcd)
counter=ActiveReadout(lcd)
lcd.installEventFilter(counter)
col.addStretch()
w.resize(930,100)
images=[]
for variant,prefix in [('', ''),(' - Zone','zone-')]:
    css=Path('PDA by Expand'+variant+'.qss').read_text(encoding='utf-8-sig')
    for path in re.findall(r'url\((.*?)\)',css): assert Path(path).is_file(),path
    app.setStyleSheet(css)
    for button,name in zip(buttons,actions):
        dummy=QToolButton()
        dummy.setObjectName(name)
        app.style().polish(dummy)
        icon=dummy.icon()
        assert not icon.isNull()
        for mode,suffix in [(QIcon.Mode.Normal,''),(QIcon.Mode.Active,'-active')]:
            expected=QIcon('PDA-Expand/'+prefix+name+suffix+'.png')
            assert expected.pixmap(26,26).toImage()==icon.pixmap(26,26,mode).toImage()
        button.setIcon(icon)
        button.setIconSize(QSize(26,26))
    w.show()
    for n in (0,788,1088,9999,788):
        lcd.display(n)
        app.processEvents()
        assert lcd.intValue()==n
    print(variant or 'Default',bar.height(),profile.height(),lcd.height(),row.geometry().height())
    images.append(w.grab().copy(0,0,w.width(),bar.height()+row.geometry().height()+18))
    assert row.geometry().height()<=24
sheet=QPixmap(w.width(),sum(p.height() for p in images)+8)
sheet.fill(QColor('#101012'))
pen=QPainter(sheet)
for y,pic in [(0,images[0]),(images[0].height()+8,images[1])]:
    pen.drawPixmap(0,y,pic)
pen.end()
assert sheet.save(str(root/'docs/previews/toolbars.png'))
