"""Document Conflict Filter 1.0.7 for MO2 2.5.2. Independent of the theme."""
import re
import traceback
from time import monotonic

import mobase
from PyQt6.QtGui import QIcon, QPixmapCache, QPainter, QRegion, QColor
from PyQt6.QtCore import Qt, QRect, QAbstractProxyModel, QEvent, QModelIndex, QObject, QPersistentModelIndex, QTimer
from PyQt6.QtWidgets import QComboBox, QWidget, QStyle, QStyleOptionSlider, QToolTip, QLCDNumber, QRadioButton, QTreeWidget, QApplication, QTreeView, QStyledItemDelegate, QStyleOptionViewItem

_DOCUMENT = re.compile(r'^(?:read[ _-]?me|licen[cs]e|change[ _-]?log|changes|history|manifesto|'
                       r'architecture|contributing|authors|credits|notes|todo)(?:[ _().\-\[][^/\\]*)?$', re.I)
_FORMATS = frozenset("txt md markdown mdown rst rtf pdf doc docx odt html htm adoc asciidoc textile".split())
_VIEWS = {'overwriteTree': 0, 'overwrittenTree': 0, 'conflictsAdvancedList': 1}


def is_document(path):
    """Match a document basename only. Never discard e.g. license.script."""
    name = str(path).replace('\\', '/').rsplit('/', 1)[-1].casefold()
    # Repository housekeeping files and Markdown are never read by the game.
    if (name.startswith(('readme_', '.git')) or name in ('.editorconfig', '.keep')
            or name.endswith(('.md', '.markdown'))):
        return True
    if '.' in name:
        name, suffix = name.rsplit('.', 1)
        if suffix not in _FORMATS:
            return False
    return bool(_DOCUMENT.fullmatch(name))


class ConflictRows(QObject):
    """Preserve the native proxy, sorting, search and context-menu indexes."""
    def __init__(self, view, enabled):
        super().__init__(view)
        self.view = view
        self.enabled = enabled
        self.column = _VIEWS[view.objectName()]
        self.hidden = set()
        count_name = {'overwriteTree':'overwriteCount','overwrittenTree':'overwrittenCount'}.get(view.objectName())
        self.count = view.window().findChild(QLCDNumber,count_name) if count_name else None
        self.original_tip = self.applied_tip = None
        self.timer = QTimer(self)
        self.timer.setSingleShot(True)
        self.timer.timeout.connect(self.apply)
        model = view.model()
        for signal in (model.modelReset, model.rowsInserted, model.rowsRemoved,
                       model.layoutChanged, model.dataChanged):
            signal.connect(self.schedule)
        self.schedule()

    def schedule(self, *args):
        self.timer.start(0)

    def apply(self):
        try:
            view = self.view
            model = view.model()
            if model is None:
                return
            root = QModelIndex()
            active = self.enabled()
            # The three native conflict views are flat. Reconcile only rows we own.
            owned = {idx.row() for idx in self.hidden if idx.isValid()}
            hidden = set()
            for row in range(model.rowCount()):
                index = model.index(row, self.column)
                if active and is_document(index.data()):
                    if row in owned or not view.isRowHidden(row, root):
                        view.setRowHidden(row, root, True)
                        hidden.add(QPersistentModelIndex(index))
                elif row in owned:
                    view.setRowHidden(row, root, False)
            self.hidden = hidden
            if self.count is not None:
                # The native LCD counts the entire list, independent of text search.
                base = model
                while isinstance(base,QAbstractProxyModel) and base.sourceModel() is not None:
                    base = base.sourceModel()
                total = base.rowCount()
                skipped = (sum(is_document(base.index(i,0).data()) for i in range(total))
                           if active and base is not model else len(hidden))
                self.count.display(total-skipped)
                tip = self.count.toolTip()
                if tip != self.applied_tip:
                    self.original_tip = tip
                if skipped:
                    self.applied_tip = f'{total-skipped} conflicting files. Excluded {skipped} documentation files.'
                    self.count.setToolTip(self.applied_tip)
                elif self.applied_tip is not None and tip == self.applied_tip:
                    self.count.setToolTip(self.original_tip or '')
                    self.applied_tip = None
        except Exception:
            traceback.print_exc()


class DialogWatcher(QObject):
    def __init__(self, window, enabled):
        super().__init__(window)
        self.enabled = enabled

    def eventFilter(self, widget, event):
        if event.type() == QEvent.Type.Show and isinstance(widget, QTreeView):
            try:
                if widget.objectName() in _VIEWS and widget.model() is not None:
                    rows = widget.findChild(ConflictRows)
                    if rows is None and self.enabled():
                        ConflictRows(widget, self.enabled)
                    elif rows is not None:
                        rows.schedule()
            except Exception:
                traceback.print_exc()
        return False


class LooseConflicts:
    """One immutable-after-publication snapshot. Origin zero wins in MO2 2.5.2."""
    def __init__(self, mods):
        self.mods = mods
        self.names = set(mods.allModsByProfilePriority())
        self.docs = set()
        self.groups = set()
        self.real = {}
        self.provides = set()
        self.wins = set()
        self.loses = set()
        self.unsafe = set()
        self.flags = {}
        self.all_flags = {}
        self.ignored = {}

    def collect(self, info):
        # findFileInfos calls this synchronously. Return False to avoid retaining
        # an extra Python list of every file in the virtual directory.
        origins = info.origins
        if not origins:
            return False
        winner = origins[0]
        if info.archive:
            self.unsafe.update(origins)
            return False
        if len(origins) == 1:
            if winner in self.names and not is_document(info.filePath):
                self.provides.add(winner)
            return False
        group = frozenset(origins).intersection(self.names)
        if not group:
            return False
        if winner not in group:
            self.unsafe.update(group)
            return False
        if is_document(info.filePath):
            if len(group) > 1:
                self.docs.add(group)
            return False
        self.provides.add(winner)
        if len(group) > 1:
            self.groups.add((winner, group))
        return False

    def finish(self):
        affected = set().union(*self.docs)
        if not affected:
            return
        # For a three-way conflict the middle provider both wins and loses.
        # Ask for actual priorities only for the ambiguous intermediate cases.
        priority = {}
        for winner, group in self.groups:
            self.wins.add(winner)
            self.loses.update(group - {winner})
            if len(group) > 2:
                for name in group:
                    if name not in priority:
                        priority[name] = self.mods.priority(name)
                lowest = min(group, key=priority.get)
                self.wins.update(group - {lowest})
            for name in group:
                self.real.setdefault(name, set()).update(group)
        for group in self.docs:
            for name in group - self.unsafe:
                self.ignored.setdefault(name, set()).update(group - {name})
        for name, peers in self.ignored.items():
            peers.difference_update(self.real.get(name, ()))
            peers.difference_update(self.unsafe)
        for name in (self.wins | self.loses | affected) - self.unsafe:
            wins, loses = name in self.wins, name in self.loses
            if not wins and not loses:
                flag = None
            elif name not in self.provides:
                flag = 'redundant'
            elif wins and loses:
                flag = 'mixed'
            else:
                flag = 'overwrite' if wins else 'overwritten'
            self.all_flags[name] = flag
            if name in affected:
                self.flags[name] = flag


class RowPaint(QStyledItemDelegate):
    """MO2's icon and version delegates also call the default delegate for backgrounds."""
    def __init__(self, owner, native):
        super().__init__(owner.view)
        self.owner = owner
        self.native = native

    def paint(self, painter, option, index):
        try:
            if self.owner.suppressed:
                first = index.siblingAtColumn(0)
                if self.owner.ui.muted(first):
                    opt = QStyleOptionViewItem(option)
                    if index.column() == 0 and first.parent().isValid():
                        parent = first.parent()
                        align = parent.data(Qt.ItemDataRole.TextAlignmentRole)
                        if align and int(align) & Qt.AlignmentFlag.AlignHCenter.value:
                            opt.rect.adjust(-self.owner.view.indentation(), 0, 0, 0)
                    # Use standard painting without MO2's document-only marker.
                    super().paint(painter, opt, index)
                    return
        except Exception:
            self.owner.fail()
        self.native.paint(painter, option, index)

    def sizeHint(self, option, index):
        return self.native.sizeHint(option, index)


class Lightning(QStyledItemDelegate):
    def __init__(self, owner, native):
        super().__init__(owner.view)
        self.owner = owner
        self.native = native

    def sizeHint(self, option, index):
        return self.native.sizeHint(option, index)

    def paint(self, painter, option, index):
        try:
            flags = self.owner.ui.symbols(index.siblingAtColumn(0))
            if flags is not None:
                rect = option.rect
                size = min(16,rect.height(),rect.width()//max(1,len(flags))-4)
                icons = []
                if size > 0:
                    for flag in flags:
                        resource = ':/MO/gui/emblem_conflict_' + flag
                        icon = QPixmapCache.find(f'{resource}_{size}')
                        if icon is None:
                            icon = QIcon(resource).pixmap(size,size)
                        if icon.isNull():
                            return self.native.paint(painter,option,index)
                        icons.append(icon)
                self.owner.rows.paint(painter, option, index)
                for i,icon in enumerate(icons):
                    painter.drawPixmap(rect.left()+4+i*(size+4),
                                       rect.top()+(rect.height()-size)//2,size,size,icon)
                return
        except Exception:
            self.owner.fail()
        self.native.paint(painter, option, index)


_LABELS = {'overwrite':'Overwrites loose files','overwritten':'Overwritten loose files',
           'mixed':'Overwrites and is overwritten','redundant':'Redundant loose files'}


class MarkerCover(QWidget):
    """Repaint just the suppressed marker rectangles with the current scrollbar style."""
    def __init__(self, bar):
        super().__init__(bar)
        self.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        self.setAttribute(Qt.WidgetAttribute.WA_NoSystemBackground)
        self.setStyleSheet('background:transparent; border:none;')
        self.hide()
        bar.installEventFilter(self)
        bar.valueChanged.connect(self.update)
        bar.rangeChanged.connect(self.update)

    def eventFilter(self, bar, event):
        if event.type() == QEvent.Type.Resize:
            self.setGeometry(bar.rect())
        return False

    def mark(self, count, remove, keep):
        self.count, self.remove, self.keep = count,remove,keep
        self.setGeometry(self.parent().rect())
        self.setVisible(bool(count and remove))
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        try:
            bar = self.parent()
            style = bar.style()
            opt = QStyleOptionSlider()
            opt.initFrom(bar)
            opt.orientation = bar.orientation()
            opt.minimum, opt.maximum = bar.minimum(), bar.maximum()
            opt.sliderPosition, opt.sliderValue = bar.sliderPosition(), bar.value()
            opt.singleStep, opt.pageStep = bar.singleStep(), bar.pageStep()
            opt.upsideDown = bar.invertedAppearance()
            cc = QStyle.ComplexControl.CC_ScrollBar
            sc = QStyle.SubControl
            track = style.subControlRect(cc,opt,sc.SC_ScrollBarGroove,bar)
            thumb = style.subControlRect(cc,opt,sc.SC_ScrollBarSlider,bar)
            step = (track.height()-3)/max(self.count,1)
            def region(i):
                return QRegion(QRect(track.left()+2,track.top()+3+int(i*step-2),
                                     max(1,thumb.width()-4),4))
            mask = QRegion()
            for i in self.remove:
                mask |= region(i)
            for i in self.keep:
                mask -= region(i)
            if not mask.isEmpty():
                painter.setClipRegion(mask)
                painter.fillRect(self.rect(),bar.palette().window())
                style.drawComplexControl(cc,opt,painter,bar)
        except Exception:
            traceback.print_exc()
            self.hide()
        finally:
            painter.end()


class ConflictDisplay(QObject):
    """Cache visible ordering on tree changes. Painting does no tree traversal."""
    def __init__(self, owner):
        super().__init__(owner)
        self.owner = owner
        self.view = view = owner.view
        self.groups = {}
        self.order = []
        self.hidden = []
        self.muted_groups = set()
        self.cover = MarkerCover(view.verticalScrollBar())
        self.timer = QTimer(self)
        self.timer.setSingleShot(True)
        self.timer.timeout.connect(self.rebuild)
        view.viewport().installEventFilter(self)
        model = view.model()
        for signal in (view.expanded,view.collapsed,model.layoutChanged,
                       model.rowsInserted,model.rowsRemoved,model.rowsMoved):
            signal.connect(self.later)
        self.filters = view.window().findChild(QTreeWidget,'filters')
        self.either = view.window().findChild(QRadioButton,'filtersOr')
        self.separator_mode = view.window().findChild(QComboBox,'filtersSeparators')
        if self.separator_mode is not None:
            self.separator_mode.currentIndexChanged.connect(self.later)
        if self.filters is not None:
            self.filters.itemChanged.connect(self.later)
            self.filters.model().modelReset.connect(self.later)
        if self.either is not None:
            self.either.toggled.connect(self.later)

    def later(self,*args):
        self.timer.start(0)

    def restore(self):
        for idx in self.hidden:
            if idx.isValid():
                self.view.setRowHidden(idx.row(),idx.parent(),False)
        self.hidden.clear()

    def clear(self):
        self.timer.stop()
        self.restore()
        self.groups.clear()
        self.muted_groups.clear()
        self.order.clear()
        self.cover.hide()

    def criterion(self):
        if self.filters is None:
            return 0
        state, others = 0, []
        role = Qt.ItemDataRole.UserRole.value
        for i in range(self.filters.topLevelItemCount()):
            item = self.filters.topLevelItem(i)
            code, value = item.data(0,role),item.data(0,role+2)
            if code == 10003:
                state = value
            elif value:
                others.append((code,value))
        if state != 1:
            return 0
        if self.either is not None and self.either.isChecked() and others:
            # These mods are enabled by definition. An OR with Active includes them.
            # Preserve matches for criteria evaluated only inside MO2's proxy.
            if any(code != 10000 or value == 1 for code,value in others):
                return 0
        return 1

    def rebuild(self):
        try:
            self.clear()
            snapshot = self.owner.snapshot
            if snapshot is None or not snapshot.flags:
                return
            positive = self.criterion()
            model = self.view.model()
            hide_empty = positive and (self.separator_mode is None or self.separator_mode.currentIndex()==0)
            def visit(parent,visible):
                children = []
                for row in range(model.rowCount(parent)):
                    idx = model.index(row,0,parent)
                    name = idx.data()
                    key = QPersistentModelIndex(idx)
                    if visible:
                        self.order.append((key,name))
                    if model.hasChildren(idx):
                        closed = not self.view.isExpanded(idx)
                        members = visit(idx,visible and not closed)
                        children.extend(members)
                        if (hide_empty and members and not self.view.isRowHidden(row,parent)
                                and all(snapshot.flags.get(n,False) is None for n in members)):
                            self.view.setRowHidden(row,parent,True)
                            self.hidden.append(key)
                        if closed and members:
                            self.groups[key] = frozenset(members)
                    else:
                        children.append(name)
                        if (positive and name in snapshot.flags and snapshot.flags[name] is None
                                and not self.view.isRowHidden(row,parent)):
                            self.view.setRowHidden(row,parent,True)
                            self.hidden.append(key)
                return children
            visit(QModelIndex(),True)
            self.update_selection()
        except Exception:
            self.owner.fail()

    def symbols(self, first):
        snap = self.owner.snapshot
        if snap is None or not snap.flags:
            return None
        if not first.model().hasChildren(first):
            name = first.data()
            if name in snap.flags:
                return (snap.flags[name],) if snap.flags[name] else ()
            return None
        members = self.groups.get(QPersistentModelIndex(first))
        if not members or members.isdisjoint(snap.flags) or not members.isdisjoint(snap.unsafe):
            return None
        flags = {snap.all_flags.get(n) for n in members}
        return tuple(f for f in _LABELS if f in flags)

    def eventFilter(self, obj, event):
        if event.type() == QEvent.Type.ToolTip:
            try:
                idx = self.view.indexAt(event.pos())
                if idx.isValid() and idx.column()==1:
                    flags = self.symbols(idx.siblingAtColumn(0))
                    if flags is not None:
                        if flags:
                            QToolTip.showText(event.globalPos(), '\n'.join(_LABELS[f] for f in flags),obj)
                        else:
                            QToolTip.hideText()
                            event.ignore()
                        return True
            except Exception:
                traceback.print_exc()
        return False

    def muted(self, first):
        return first.data() in self.owner.suppressed or (
            bool(self.muted_groups) and QPersistentModelIndex(first) in self.muted_groups)

    def update_selection(self):
        owner = self.owner
        selected = set()
        for idx in self.view.selectionModel().selectedRows(0):
            selected.update(self.groups.get(QPersistentModelIndex(idx),(idx.data(),)))
        hidden, real = set(), set()
        for name in selected:
            hidden.update(owner.ignored.get(name,()))
            real.update(owner.real.get(name,()))
        owner.suppressed = hidden - real - selected
        real.difference_update(selected)
        self.muted_groups = {key for key,names in self.groups.items()
                             if not names.isdisjoint(owner.suppressed) and names.isdisjoint(real)}
        remove,keep = [],[]
        if owner.suppressed:
            for i,(key,name) in enumerate(self.order):
                if name in owner.suppressed or key in self.muted_groups:
                    remove.append(i)
                elif (name in real or not self.groups.get(key,frozenset()).isdisjoint(real)
                      or isinstance(key.data(Qt.ItemDataRole.UserRole.value+5),QColor)):
                    keep.append(i)
        self.cover.mark(len(self.order),remove,keep)
        self.view.viewport().update()



class AutomaticConflicts(QObject):
    """Coalesce refresh bursts and read one or more directories per event-loop turn."""
    def __init__(self, plugin, view):
        super().__init__(view)
        self.plugin = plugin
        self.view = view
        self.host = plugin.organizer
        self.mods = self.host.modList()
        self.flags = {}
        self.ignored = {}
        self.suppressed = set()
        self.pending = None
        self.snapshot = None
        self.real = {}
        self.ui = ConflictDisplay(self)
        self.timer = QTimer(self)
        self.timer.setSingleShot(True)
        self.timer.timeout.connect(self.step)
        self.rearm = QTimer(self)
        self.rearm.setSingleShot(True)
        self.rearm.timeout.connect(self.watch_refresh)
        self.rows = RowPaint(self, view.itemDelegate())
        self.bolts = Lightning(self, view.itemDelegateForColumn(1))
        view.setItemDelegate(self.rows)
        view.setItemDelegateForColumn(1, self.bolts)
        # PDA Column Icons can initialize before or after this independent plugin.
        names = view.itemDelegateForColumn(0)
        if type(names).__name__ == 'ModCells' and getattr(names, 'native', None) is self.rows.native:
            names.native = self.rows
        view.selectionModel().selectionChanged.connect(self.selection)
        view.model().modelReset.connect(self.schedule)
        for event in ('onModInstalled', 'onModRemoved', 'onModMoved'):
            getattr(self.mods, event)(self.schedule)
        self.mods.onModStateChanged(self.states_changed)
        self.host.onProfileChanged(self.schedule)
        self.host.onPluginDisabled(plugin.name(), self.schedule)
        self.host.onPluginEnabled(plugin.name(), self.schedule)
        self.watch_refresh()
        self.schedule()

    def states_changed(self, states):
        # MO2 picks the overload by argument count: *args selects the deprecated one.
        self.schedule()

    def watch_refresh(self):
        # Never run immediately. Re-arm only after MO2 clears one-shot callbacks.
        self.host.onNextRefresh(self.refreshed, False)

    def refreshed(self):
        self.rearm.start(0)
        self.schedule()

    def schedule(self, *args):
        self.pending = None
        self.flags = {}
        self.ignored = {}
        self.suppressed = set()
        self.snapshot = None
        self.ui.clear()
        self.view.viewport().update()
        self.timer.start(300)

    def selection(self, *args):
        try:
            self.ui.update_selection()
        except Exception:
            self.fail()

    def fail(self):
        traceback.print_exc()
        self.timer.stop()
        self.pending = None
        self.flags = {}
        self.ignored = {}
        self.suppressed = set()
        self.snapshot = None
        self.ui.clear()
        self.view.viewport().update()

    def step(self):
        try:
            if not self.plugin.enabled():
                return
            if self.pending is None:
                self.pending = LooseConflicts(self.mods)
                self.paths = ['']
                self.seen = {''}
            snapshot = self.pending
            deadline = monotonic() + .006
            while self.paths:
                path = self.paths.pop()
                self.host.findFileInfos(path, snapshot.collect)
                for child in self.host.listDirectories(path):
                    if not child or child in ('.', '..') or '/' in child or '\\' in child:
                        continue
                    key = path + '\\' + child if path else child
                    if key.casefold() not in self.seen:
                        self.seen.add(key.casefold())
                        self.paths.append(key)
                if snapshot is not self.pending:
                    return
                if self.paths and monotonic() >= deadline:
                    self.timer.start(1)
                    return
            snapshot.finish()
            self.flags = snapshot.flags
            self.ignored = snapshot.ignored
            self.real = snapshot.real
            self.pending = None
            self.seen.clear()
            self.snapshot = snapshot
            self.ui.rebuild()
            self.view.viewport().update()
        except Exception:
            self.fail()



class DocumentConflictFilter(mobase.IPlugin):
    def name(self):
        return 'Document Conflict Filter'

    def localizedName(self):
        return self.name()

    def author(self):
        return 'Expand'

    def description(self):
        return 'Skip documentation and repository files in conflict lists, mod lightning icons and row highlights.'

    def version(self):
        return mobase.VersionInfo(1, 0, 7, mobase.ReleaseType.FINAL)

    def settings(self):
        return []

    def requirements(self):
        return []

    def init(self, organizer):
        self.organizer = organizer
        organizer.onUserInterfaceInitialized(self.start)
        return True

    def enabled(self):
        return self.organizer.isPluginEnabled(self.name())

    def start(self, window):
        self.watcher = DialogWatcher(window, self.enabled)
        QApplication.instance().installEventFilter(self.watcher)
        view = window.findChild(QTreeView, 'modList')
        if (view is not None and view.model() is not None and view.model().columnCount() == 11
                and view.itemDelegateForColumn(1) is not None):
            try:
                self.automatic = AutomaticConflicts(self, view)
            except Exception:
                traceback.print_exc()


def createPlugin():
    return DocumentConflictFilter()
