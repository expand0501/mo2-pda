"""PDA by Expand 1.0.4. Optional MO2 2.5.2 icon cache provider."""
from pathlib import Path
import traceback
import re

import mobase
from PyQt6.QtCore import Qt, QPoint, QRect, QTimer, QUrl, QObject, QEvent
from PyQt6.QtGui import QIcon, QImage, QPixmap, QPixmapCache, QPainter, QColor, QPalette, QFont
from PyQt6.QtWidgets import QToolTip, QWidget, QLCDNumber, QStyle, QStyleOptionViewItem, QFileIconProvider, QApplication, QTreeView, QAbstractItemView, QStyledItemDelegate, QLabel, QCheckBox, QSizePolicy, QPushButton

# IconDelegate::paintIcons uses the resource name followed by a logical size.
native_icon = QIcon
GUI = """emblem_conflict_overwrite emblem_conflict_overwritten emblem_conflict_mixed
emblem_conflict_redundant archive_loose_conflict_overwrite archive_loose_conflict_overwritten
archive_conflict_winner archive_conflict_loser archive_conflict_mixed
emblem_backup problem emblem_notendorsed emblem_notes emblem_hidden_files
alternate_game tracked""".split()
CONTENT = "interface texture mesh script sound menu inifile".split()


class ColumnIcons:
    def __init__(self, folder):
        self.pixels = {}
        self.owned = {}
        for name in GUI + CONTENT:
            source = QPixmap(str(folder / ('pda-' + name + '.png')))
            if source.isNull():
                continue
            prefix = ':/MO/gui/content/' if name in CONTENT else ':/MO/gui/'
            for size in range(1, 17):
                self.pixels[f'{prefix}{name}_{size}'] = source.scaledToWidth(
                    size, Qt.TransformationMode.SmoothTransformation)

    def sync(self, enabled):
        changed = False
        if not enabled:
            for key, identity in self.owned.items():
                current = QPixmapCache.find(key)
                if current is not None and current.cacheKey() == identity:
                    QPixmapCache.remove(key)
                    changed = True
            self.owned.clear()
            return changed
        for key, image in self.pixels.items():
            current = QPixmapCache.find(key)
            if current is not None and current.cacheKey() == image.cacheKey():
                continue
            if QPixmapCache.insert(key, image):
                self.owned[key] = image.cacheKey()
                changed = True
        return changed


EXTENSIONS = {
    'script': 'script lua py',
    'config': 'ltx ini cfg toml json yaml yml',
    'xml': 'xml',
    'image': 'dds png jpg jpeg bmp tga tif tiff webp',
    'sound': 'ogg wav flac mp3',
    'mesh': 'ogf omf object skl skls',
    'library': 'dll pyd',
    'application': 'exe com',
    'archive': 'db zip 7z rar tar gz xdb',
}
FILE_TYPES = {ext: name for name, extensions in EXTENSIONS.items() for ext in extensions.split()}


def file_kind(filename):
    ext = filename.rpartition('.')[2].casefold() if '.' in filename else ''
    if ext.startswith('db') and ext[2:].isdecimal():
        return 'archive'
    return FILE_TYPES.get(ext, 'document')


def tint_status(opt, allow_red=True):
    if opt.state & QStyle.StateFlag.State_Selected:
        return False
    role = QPalette.ColorRole.Text
    color = opt.palette.color(role).name()
    if color in ('#008000', '#00ff00'):
        opt.palette.setColor(role, QColor('#a4b99b'))
    elif allow_red and color in ('#ff0000', '#800000'):
        opt.palette.setColor(role, QColor('#ec9486'))
    else:
        return False
    return True


class Decorations(QStyledItemDelegate):
    """Keep native data and selection, only substitute recognized decorations."""
    def __init__(self, view, folder, kind):
        super().__init__(view)
        self.kind = kind
        self.matches = []
        if kind == 'data':
            self.view = view
            self.art = {}
            for key in [*EXTENSIONS, 'document', 'folder', 'folder-open']:
                path = folder / (key + '.png')
                if path.is_file():
                    self.art[key] = QIcon(str(path))
            generic = QFileIconProvider().icon(QFileIconProvider.IconType.Folder)
            self.directory = generic.pixmap(16, 16).toImage()
            self.seen_directory = None
        if kind == 'log':
            for name in ('debug', 'information', 'warning', 'problem'):
                original = native_icon(':/MO/gui/' + name).pixmap(16, 16)
                replacement = QIcon(str(folder / (name + '.png')))
                if not original.isNull() and not replacement.pixmap(16, 16).isNull():
                    self.matches.append((original.toImage(), replacement))
        self.failed = False

    def initStyleOption(self, option, index):
        super().initStyleOption(option, index)
        if self.kind == 'provider':
            tint_status(option)
            return
        if self.failed or (self.kind == 'log' and option.icon.isNull()):
            return
        try:
            if self.kind == 'data':
                # MO2 also supplies the shared directory pixmap for empty folders.
                is_folder = index.model().hasChildren(index)
                # Reuse Qt's prepared image. A second DecorationRole request can
                # enqueue another asynchronous icon lookup in FileTreeModel.
                if not option.icon.isNull():
                    image = option.icon.pixmap(16, 16).toImage()
                    if is_folder and self.seen_directory is None and not image.isNull():
                        self.seen_directory = image
                    elif not is_folder and not image.isNull():
                        is_folder = image == self.directory or image == self.seen_directory
                if is_folder:
                    key = 'folder-open' if self.view.isExpanded(index) else 'folder'
                else:
                    key = file_kind(option.text)
                if key in self.art:
                    option.icon = self.art[key]
            else:
                image = option.icon.pixmap(16, 16).toImage()
                for native, replacement in self.matches:
                    if native == image:
                        option.icon = replacement
                        break
        except Exception:
            self.failed = True
            traceback.print_exc()


class ActiveReadout(QObject):
    """Format MO2's current LCD value only when the widget repaints."""
    def eventFilter(self, widget, event):
        if event.type() != QEvent.Type.Paint:
            return False
        try:
            painter = QPainter(widget)
            try:
                painter.fillRect(widget.rect(), QColor('#121314'))
                painter.setPen(QColor('#3d3e3e'))
                painter.drawRect(widget.rect().adjusted(0, 0, -1, -1))
                text = str(widget.intValue())
                font = QFont('Consolas')
                font.setBold(True)
                font.setPixelSize(max(10,min(17,widget.height()-5)))
                painter.setFont(font)
                while painter.fontMetrics().horizontalAdvance(text) > widget.width()-8 and font.pixelSize()>9:
                    font.setPixelSize(font.pixelSize()-1)
                    painter.setFont(font)
                painter.setPen(QColor('#ebd884'))
                painter.drawText(widget.rect(), Qt.AlignmentFlag.AlignCenter, text)
            finally:
                painter.end()
            return True
        except Exception:
            widget.removeEventFilter(self)
            traceback.print_exc()
            return False


class ModCells(QStyledItemDelegate):
    """Keep MO2's own painting for ordinary names and group summaries."""
    def __init__(self, view, previous, folder, column):
        super().__init__(view)
        self.previous = previous
        self.native = previous if previous is not None else view.itemDelegate()
        self.failed = False
        self.images = []
        self.marks = []
        if column == 7:
            for name in ('version_date', 'update_available'):
                old = native_icon(':/MO/gui/' + name).pixmap(16,16)
                new = QIcon(str(folder / (name+'.png')))
                if name == 'update_available':
                    self.update_image = old.toImage()
                if not old.isNull() and not new.pixmap(16,16).isNull():
                    self.images.append((old.toImage(), new))
            # MO2 draws these two over a collapsed separator, in this order.
            for name in ('update_available', 'warning'):
                old = native_icon(':/MO/gui/' + name).pixmap(16,16)
                new = QIcon(str(folder / (name+'.png')))
                if not old.isNull() and not new.pixmap(16,16).isNull():
                    self.marks.append((old.toImage(), new))

    def paint(self, painter, option, index):
        if not self.failed:
            try:
                if self.decorate(painter, option, index):
                    return
            except Exception:
                self.failed = True
                traceback.print_exc()
        self.native.paint(painter, option, index)

    def decorate(self, painter, option, index):
        if index.column() == 0:
            align = index.data(Qt.ItemDataRole.TextAlignmentRole)
            if not align or not int(align) & Qt.AlignmentFlag.AlignHCenter.value:
                return False
            opt = QStyleOptionViewItem(option)
            self.initStyleOption(opt, index)
            if (opt.palette.color(QPalette.ColorRole.Text) == QColor(Qt.GlobalColor.darkRed)
                    and not opt.state & QStyle.StateFlag.State_Selected):
                opt.palette.setColor(QPalette.ColorRole.Text, QColor('#ec9486'))
                self.parent().style().drawControl(QStyle.ControlElement.CE_ItemViewItem,
                                                  opt, painter, self.parent())
                return True
            return False

        if index.model().hasChildren(index):
            return self.group_marks(painter, option, index)
        opt = QStyleOptionViewItem(option)
        self.initStyleOption(opt, index)
        replaced = update = False
        if not opt.icon.isNull():
            image = opt.icon.pixmap(16,16).toImage()
            for old, replacement in self.images:
                if old == image:
                    opt.icon = replacement
                    replaced = True
                    update = old == self.update_image
                    break
        if not tint_status(opt, allow_red=update) and not replaced:
            return False
        view = self.parent()
        view.style().drawControl(QStyle.ControlElement.CE_ItemViewItem, opt, painter, view)
        return True

    def group_marks(self, painter, option, index):
        """Swap the update and downgrade icons MO2 paints on a collapsed separator."""
        view = self.parent()
        if len(self.marks) != 2 or view.isExpanded(index.siblingAtColumn(0)):
            return False
        model = index.model()
        found = [False, False]
        for row in range(model.rowCount(index)):
            child = model.index(row, index.column(), index)
            # MO2 sets a bold font only for an available update or downgrade.
            font = child.data(Qt.ItemDataRole.FontRole)
            if not isinstance(font, QFont) or not font.bold():
                continue
            icon = child.data(Qt.ItemDataRole.DecorationRole)
            if not isinstance(icon, QIcon):
                continue
            image = icon.pixmap(16,16).toImage()
            for i, (old, _) in enumerate(self.marks):
                found[i] = found[i] or old == image
            if all(found):
                break
        if not any(found):
            return False
        # MO2 can be set to hide these icons. Equal pictures mean it drew none.
        base = view.itemDelegate()
        if self.snapshot(self.native, option, index) == self.snapshot(base, option, index):
            return False
        base.paint(painter, option, index)
        style = view.style()
        margin = style.pixelMetric(QStyle.PixelMetric.PM_FocusFrameHMargin, None, view) + 1
        size = style.pixelMetric(QStyle.PixelMetric.PM_SmallIconSize, None, view)
        left = option.rect.x()
        for present, (_, icon) in zip(found, self.marks):
            if present:
                icon.paint(painter, QRect(left, option.rect.y(), size + 2*margin, option.rect.height()))
                left += size + margin
        return True

    @staticmethod
    def snapshot(delegate, option, index):
        image = QImage(option.rect.size(), QImage.Format.Format_ARGB32_Premultiplied)
        image.fill(0)
        opt = QStyleOptionViewItem(option)
        opt.rect = QRect(QPoint(0,0), option.rect.size())
        painter = QPainter(image)
        try:
            delegate.paint(painter, opt, index)
        finally:
            painter.end()
        return image


class GroupRules(QWidget):
    """Decorate just the visible band, independent of column order and width."""
    def __init__(self, view):
        super().__init__(view.viewport())
        self.view = view
        self.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        self.setAttribute(Qt.WidgetAttribute.WA_NoSystemBackground)
        self.setStyleSheet('background: transparent; border: none;')
        self.setGeometry(view.viewport().rect())
        view.viewport().installEventFilter(self)
        self.show()

    def eventFilter(self, widget, event):
        if event.type() == QEvent.Type.Resize:
            self.setGeometry(widget.rect())
        return False

    def moveEvent(self, event):
        # QAbstractScrollArea moves viewport children along with the contents.
        if not event.pos().isNull():
            self.move(0, 0)

    def paintEvent(self, event):
        painter = QPainter(self)
        try:
            clip = event.rect()
            y_start = clip.top()
            index = self.view.indexAt(QPoint(0, y_start))
            line = QColor(165,165,165,65)
            selection = self.view.selectionModel()
            accent = QColor('#e0ca60')
            while index.isValid():
                rect = self.view.visualRect(index)
                if rect.isEmpty() or rect.top() > clip.bottom() or rect.bottom() < y_start:
                    break
                name = index.siblingAtColumn(0)
                font = name.data(Qt.ItemDataRole.FontRole)
                if isinstance(font, QFont) and font.bold() and font.italic():
                    alignment = name.data(Qt.ItemDataRole.TextAlignmentRole)
                    if alignment and int(alignment) & Qt.AlignmentFlag.AlignHCenter.value:
                        for y in (rect.top(), rect.bottom()):
                            painter.fillRect(0, y, self.width(), 1, line)
                if selection is not None and selection.isSelected(name):
                    painter.fillRect(0, rect.top(), 2, rect.height(), accent)
                y_start = rect.bottom()+1
                if y_start > clip.bottom():
                    break
                index = self.view.indexAt(QPoint(0, y_start))
        except Exception:
            self.hide()
            traceback.print_exc()
        finally:
            painter.end()


class ContentTips(QObject):
    """Use the existing MO2 tooltip, including localization and grouped content."""
    def __init__(self, view, folder):
        super().__init__(view)
        self.view = view
        self.sources = {}
        for key in CONTENT:
            path = folder / ('pda-' + key + '.png')
            if path.is_file() and not QPixmap(str(path)).isNull():
                uri = bytes(QUrl.fromLocalFile(str(path.resolve())).toEncoded()).decode('ascii')
                self.sources[f'<img src=":/MO/gui/content/{key}" width=32/>'] = (
                    f'<img src="{uri}" width="22" height="22"/>')
        view.viewport().installEventFilter(self)

    def eventFilter(self, viewport, event):
        if event.type() != QEvent.Type.ToolTip:
            return False
        try:
            index = self.view.indexAt(event.pos())
            if not index.isValid() or index.column() != 3:
                return False
            delegate = self.view.itemDelegateForColumn(3)
            if delegate is None:
                return False
            option = QStyleOptionViewItem()
            option.initFrom(self.view)
            option.rect = self.view.visualRect(index)
            if not delegate.helpEvent(event, self.view, option, index):
                return False
            if event.isAccepted():
                native = QToolTip.text()
                styled = native
                for old, new in self.sources.items():
                    styled = styled.replace(old, new)
                if styled != native:
                    QToolTip.showText(event.globalPos(), styled, viewport, option.rect)
            return True
        except Exception:
            viewport.removeEventFilter(self)
            traceback.print_exc()
            return False


class DownloadCells(QStyledItemDelegate):
    """Keep the native progress painter for all states without a status tint."""
    def __init__(self, view, folder):
        super().__init__(view)
        self.view = view
        self.native = view.itemDelegate()
        self.warning = QIcon(str(folder / 'warning.png'))
        self.widths = {}
        self.fitted = False
        self.fit_timer = QTimer(self)
        self.fit_timer.setSingleShot(True)
        self.fit_timer.timeout.connect(self.fit)
        view.installEventFilter(self)
        if view.isVisible():
            self.fit_timer.start(0)

    def eventFilter(self, widget, event):
        if event.type() == QEvent.Type.Show and not self.fitted:
            self.fit_timer.start(0)
        return False

    def fit(self):
        header = self.view.header()
        if header.count() < 4 or not self.view.isVisible():
            return
        metrics = self.view.fontMetrics()
        widths = {i:header.sectionSize(i) for i in range(4)}
        if not widths[0]:
            return
        spare = max(0, widths[0] - metrics.horizontalAdvance('M'*12))
        for col, sample in ((1,'Downloaded'),(3,'28-Dec-26 23:59'),(2,'999.99 MB')):
            if widths[col]:
                delta = min(spare, max(0, metrics.horizontalAdvance(sample)+18-widths[col]))
                if delta:
                    self.widths.setdefault(0, widths[0])
                    self.widths[col] = widths[col]
                    self.view.setColumnWidth(0, self.view.columnWidth(0)-delta)
                    self.view.setColumnWidth(col, widths[col]+delta)
                    spare -= delta
        self.fitted = True
        self.applied = {i:self.view.columnWidth(i) for i in self.widths}

    def detach(self):
        self.fit_timer.stop()
        self.view.removeEventFilter(self)
        if self.widths and all(self.view.columnWidth(i)==w for i,w in self.applied.items()):
            for i,w in self.widths.items():
                self.view.setColumnWidth(i,w)

    def paint(self, painter, option, index):
        try:
            opt = QStyleOptionViewItem(option)
            self.initStyleOption(opt,index)
            if index.column()==0 and not opt.icon.isNull() and not self.warning.isNull():
                # MO2 2.5.2 provides only the missing-information warning here.
                opt.icon = self.warning
            elif index.column()==1 and not opt.state & QStyle.StateFlag.State_Selected:
                color = { '#008000':'#a4b99b', '#808000':'#d6c581',
                          '#800000':'#ec9486', '#000080':'#a7bdcf' }.get(
                              opt.palette.color(QPalette.ColorRole.Text).name())
                if color is None:
                    return self.native.paint(painter,option,index)
                opt.palette.setColor(QPalette.ColorRole.Text,QColor(color))
            else:
                return self.native.paint(painter,option,index)
            self.view.style().drawControl(QStyle.ControlElement.CE_ItemViewItem,opt,painter,self.view)
        except Exception:
            self.native.paint(painter,option,index)


class PanelStyle:
    def __init__(self, window):
        self.window = window
        self.delegates = []
        self.downloads = None
        self.policies = []
        self.cells = []
        self.rules = None
        self.tips = None
        self.counter = window.findChild(QLCDNumber, 'activeModsCounter')
        self.readout = None
        self.clear = window.findChild(QPushButton, 'clearFiltersButton')
        self.clear_css = None
        self.label = window.findChild(QLabel, 'apistats')
        self.applied = self.original = None

    def attach(self, folder):
        downloads = self.window.findChild(QTreeView, 'downloadView')
        if downloads is not None and all(downloads.itemDelegateForColumn(i) is None for i in (0,1)):
            self.downloads = DownloadCells(downloads,folder)
            for i in (0,1):
                downloads.setItemDelegateForColumn(i,self.downloads)
        if self.counter is not None:
            self.readout = ActiveReadout(self.counter)
            self.counter.installEventFilter(self.readout)
            self.counter.update()
        mods = self.window.findChild(QTreeView, 'modList')
        if mods is not None and mods.model() is not None and mods.model().columnCount() >= 11:
            # MO2 2.5.2 logical columns stay fixed when users move headings.
            for col in (0, 7):
                prior = mods.itemDelegateForColumn(col)
                if col == 0 and prior is not None:
                    continue
                if col == 7 and (prior is None or prior.metaObject().className() not in
                                 ('QItemDelegate', 'ModListVersionDelegate')):
                    continue
                cell = ModCells(mods, prior, folder, col)
                self.cells.append((mods, col, cell))
                mods.setItemDelegateForColumn(col, cell)
            self.rules = GroupRules(mods)
            self.tips = ContentTips(mods, folder)
            mods.viewport().update()
        for name, column, kind in [('logList', 1, 'log'), ('dataTree', 0, 'data'),
                                   ('dataTree', 1, 'provider')]:
            view = self.window.findChild(QAbstractItemView, name)
            if view is None or view.itemDelegateForColumn(column) is not None:
                continue
            if view.itemDelegate().metaObject().className() != 'QStyledItemDelegate':
                continue
            delegate = Decorations(view, folder, kind)
            self.delegates.append((view, column, delegate))
            view.setItemDelegateForColumn(column, delegate)
            view.viewport().update()
        for name in ('dataTabShowOnlyConflicts', 'dataTabShowFromArchives'):
            control = self.window.findChild(QCheckBox, name)
            if control is not None:
                policy = control.sizePolicy()
                self.policies.append((control, policy))
                compact = QSizePolicy(policy)
                compact.setHorizontalPolicy(QSizePolicy.Policy.Maximum)
                control.setSizePolicy(compact)

    def tint(self):
        if self.clear is not None:
            css = self.clear.styleSheet()
            if self.clear_css is None or css != self.clear_css[1]:
                tinted = re.sub(r'(?i)(border(?:-color)?\s*:[^;{}]*?)(?:red|#ff0000|#f00)\b',
                                r'\1#827749', css)
                self.clear_css = (css, tinted)
                if tinted != css:
                    self.clear.setStyleSheet(tinted)
        if self.label is None:
            return
        css = self.label.styleSheet()
        if css == self.applied:
            return
        self.applied = None
        for native, bg, fg in [('darkgreen', '#27352c', '#b8d3bd'),
                               ('rgb(226, 192, 0)', '#453b20', '#ffe184'),
                               ('darkred', '#482627', '#ffb0a4')]:
            if 'background-color: ' + native + ';' in css:
                self.original = css
                self.applied = css.replace(native, bg).replace('color: white;', 'color: '+fg+';').replace('color: black;', 'color: '+fg+';')
                self.label.setStyleSheet(self.applied)
                break

    def detach(self):
        if self.downloads is not None:
            cells = self.downloads
            cells.detach()
            for i in (0,1):
                if cells.view.itemDelegateForColumn(i) is cells:
                    cells.view.setItemDelegateForColumn(i,None)
            cells.deleteLater()
            self.downloads = None
        if self.clear_css and self.clear.styleSheet() == self.clear_css[1]:
            self.clear.setStyleSheet(self.clear_css[0])
        if self.tips is not None:
            self.tips.view.viewport().removeEventFilter(self.tips)
            self.tips.deleteLater()
            self.tips = None
        if self.rules is not None:
            self.rules.parent().removeEventFilter(self.rules)
            self.rules.hide()
            self.rules.deleteLater()
            self.rules = None
        if self.readout is not None:
            self.counter.removeEventFilter(self.readout)
            self.readout.deleteLater()
            self.counter.update()
            self.readout = None
        for view, col, cell in self.cells:
            if view.itemDelegateForColumn(col) is cell:
                view.setItemDelegateForColumn(col, cell.previous)
                view.viewport().update()
            cell.deleteLater()
        self.cells.clear()
        for view, column, delegate in self.delegates:
            if view.itemDelegateForColumn(column) is delegate:
                view.setItemDelegateForColumn(column, None)
                view.viewport().update()
            delegate.deleteLater()
        for control, policy in self.policies:
            control.setSizePolicy(policy)
        if self.label is not None and self.applied and self.label.styleSheet() == self.applied:
            self.label.setStyleSheet(self.original)


class PDAColumnIcons(mobase.IPlugin):
    def name(self):
        return 'PDA Column Icons'

    def localizedName(self):
        return self.name()

    def author(self):
        return 'Expand'

    def description(self):
        return 'PDA by Expand icons for Conflicts, Flags and Anomaly Content.'

    def version(self):
        return mobase.VersionInfo(1, 0, 4, mobase.ReleaseType.FINAL)

    def settings(self):
        return []

    def requirements(self):
        return []

    def init(self, organizer):
        self.organizer = organizer
        organizer.onUserInterfaceInitialized(self.start)
        return True

    def start(self, window):
        self.window = window
        self.panels = None
        self.panel_failed = False
        self.timer = QTimer(window)
        self.view = window.findChild(QTreeView, 'modList')
        self.icons = None
        if self.view is None:
            return
        self.timer.timeout.connect(self.refresh)
        # Qt evicts cached pixmaps. Recheck outside the delegates and paint loop.
        self.timer.start(2500)
        self.refresh()

    def refresh(self):
        try:
            sheet = QApplication.instance().styleSheet()
            file_name = QUrl(sheet).fileName().casefold() if sheet.startswith('file:') else ''
            active = (file_name in ('pda by expand.qss', 'pda by expand - zone.qss') or 'PDA-Expand/led-on.png' in sheet)
            if active and self.organizer.isPluginEnabled(self.name()):
                if self.icons is None:
                    folder = Path(QApplication.applicationDirPath()) / 'stylesheets' / 'PDA-Expand'
                    self.icons = ColumnIcons(folder)
                if self.icons.sync(True):
                    self.view.viewport().update()
            elif self.icons is not None:
                if self.icons.sync(False):
                    self.view.viewport().update()
                self.icons = None
            if not self.panel_failed:
                try:
                    if self.icons is not None:
                        if self.panels is None:
                            self.panels = PanelStyle(self.window)
                            self.panels.attach(Path(QApplication.applicationDirPath()) / 'stylesheets' / 'PDA-Expand')
                        self.panels.tint()
                    elif self.panels is not None:
                        self.panels.detach()
                        self.panels = None
                except Exception:
                    self.panel_failed = True
                    traceback.print_exc()
                    if self.panels is not None:
                        try:
                            self.panels.detach()
                        except RuntimeError:
                            traceback.print_exc()
                        self.panels = None
        except Exception:
            self.timer.stop()
            traceback.print_exc()


def createPlugin():
    return PDAColumnIcons()
