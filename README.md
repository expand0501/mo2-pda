# MO2 PDA theme by Expand 1.0.7

[Download the latest release](https://github.com/expand0501/mo2-pda/releases/latest) · [Русский](#русский) · [Report a bug](https://github.com/expand0501/mo2-pda/issues)

A graphite theme for Mod Organizer 2.5.2 inspired by the PDA in S.T.A.L.K.E.R. Anomaly. Yellow lamps show enabled mods. **PDA by Expand** uses the globe and gear icons. **PDA by Expand - Zone** uses the satellite dish and gas mask.

![PDA by Expand above and PDA by Expand - Zone below](docs/previews/toolbars.png)

The stylesheet works on its own. **PDA Column Icons** adds custom icons, a single yellow selection stripe and download status colors. **Document Conflict Filter** works independently and removes documentation and repository file collisions from supported conflict displays. Both plugins are optional.

[Main view](docs/previews/main.png) · [Downloads](docs/previews/downloads.png) · [Mod list](docs/previews/mod-cells.png) · [Content tooltip](docs/previews/content-tooltip.png)

## Installation

1. Download the latest `MO2_PDA_theme_by_Expand` ZIP from Releases and extract it to a temporary folder. Close MO2.
2. Merge the extracted `stylesheets` folder into the folder containing `ModOrganizer.exe`. Both QSS files and `PDA-Expand` belong directly inside MO2's `stylesheets` folder.
3. For either optional plugin, copy its individual `.py` file into MO2's `plugins` folder. Enable MO2's Python plugin loader.
4. Start MO2 and choose **PDA by Expand** or **PDA by Expand - Zone** under **Settings → Theme**. Drag the gap between panes to resize them.

To uninstall, switch themes, close MO2 and remove only the files from this package. Keep all other stylesheets and plugins. No game files or profile changes are needed.

## Русский

[Скачать последнюю версию](https://github.com/expand0501/mo2-pda/releases/latest) · [Сообщить об ошибке](https://github.com/expand0501/mo2-pda/issues)

Графитовая тема для Mod Organizer 2.5.2 в стиле КПК из S.T.A.L.K.E.R. Anomaly. Жёлтые индикаторы показывают включённые моды. На панели **PDA by Expand** изображены глобус и шестерёнка, а на панели **PDA by Expand - Zone** — спутниковая антенна и противогаз.

1. Скачайте последнюю версию архива `MO2_PDA_theme_by_Expand`, распакуйте его во временную папку и закройте MO2.
2. Скопируйте папку `stylesheets` в каталог с `ModOrganizer.exe`, объединив её с существующей папкой.
3. По желанию скопируйте один или оба файла из `plugins` в одноимённую папку MO2. Для них нужен встроенный загрузчик Python.
4. Запустите MO2 и выберите **PDA by Expand** или **PDA by Expand - Zone** в настройках темы.

**PDA Column Icons** меняет значки, выделение строк и оформление загрузок. **Document Conflict Filter** исключает README, лицензии, прочую документацию и служебные файлы репозитория из поддерживаемых представлений конфликтов. Он не меняет файлы и приоритеты. Счётчики MO2 за пределами вкладки конфликтов, инвертированные фильтры, некоторые сочетания «Или» и конфликты в архивах могут сохранять исходные результаты.

Для удаления смените тему, закройте MO2 и удалите только файлы из архива.

## Credits and support

Theme, artwork and plugins by Expand. [CC BY-NC-SA 4.0](LICENSE). This is an independent project. When reporting a problem, include your MO2 version, display scaling, toolbar variant, enabled plugins and a screenshot.

## Scope and testing

Target MO2 2.5.2. The screenshots are offscreen Qt 6.12.1 Fusion widget tests using illustrative rows and the PDA toolbar icons. The detail shot overlays a real menu and a label styled with the tooltip rule. No actual download runs. MO2's Qt 6.7.1 runtime, high DPI scaling, custom separator colors and plugin dialogs still need live verification. The serial plate sits at the right of the menu bar, above the toolbar actions.

The theme styles the four mod list buttons for options, folders, restore and backup. It supplies 11 toolbar icons through [MO2 action styling](https://github.com/ModOrganizer2/modorganizer/blob/v2.5.2/src/mainwindow.cpp#L519-L576). Corresponding menu actions share the icons. MO2 draws notification counts. The active state is yellow where Qt requests it. The [conflict delegate](https://github.com/ModOrganizer2/modorganizer/blob/v2.5.2/src/modconflicticondelegate.cpp) uses native resources unless the optional plugin supplies replacements.

## Optional PDA Column Icons

[See the 23 icons at two sizes](docs/previews/columns.png)

1. Close MO2. Install the stylesheet files and shared folder as above, including the new PNGs.
2. Copy plugins/PDAColumnIcons.py into the plugins folder beside ModOrganizer.exe. The built-in Python plugin loader must be enabled. No separate Python installation is needed.
3. Restart MO2 with either PDA theme selected. Check PDA Column Icons in Settings → Plugins. Use the mod list header menu to show Conflicts, Flags and Content if hidden. A blank cell is normal when no flag or conflict applies.
4. Check an existing winning, losing or mixed mod, a mod with notes and a mod with scripts. Look for a lightning symbol, folded note and angle brackets. Switch themes to check native fallback. To uninstall, close MO2 and remove only PDAColumnIcons.py from plugins.

The plugin supplies temporary [Qt pixmap cache entries](https://github.com/ModOrganizer2/modorganizer/blob/v2.5.2/src/icondelegate.cpp#L45-L65) for all nine drawable conflicts, seven drawable flags and seven Anomaly content types. MO2 decides which cells receive icons. The plugin leaves mod state, conflict calculation, and column visibility alone. It replaces recognized image tags in the Content column tooltip, using the existing PDA artwork. It checks cache ownership every 2.5 seconds while active. Native artwork can briefly return after cache eviction. Other plugins using identical keys may conflict. Avoid combining icon replacements. The cache keys are internal to MO2 2.5.2 and could change in later versions.

## Panel styling

[Downloads and filter switches before and after](docs/previews/downloads-comparison.png) · [And and Or states](docs/previews/selectors.png)

Both stylesheets include the lamp textures and Downloads Refresh button. PDAColumnIcons.py also provides the amber missing-information warning and status colors. On first display, Status, Filetime and Size can borrow width from Name. A narrow pane or a longer translation can still elide text. MO2 handles progress, metadata, sorting and tooltips. Run tools/check_downloads.py with PyQt6 for a simulated panel.

Update both QSS files and the shared assets and the Python plugin together. The optional plugin also styles [log severity icons and API quota colors](docs/previews/log.png), folders and Data filters. MO2 still supplies the API thresholds, notifications and log messages. The plugin checks the API label on the existing timer. Theme changes can take up to 2.5 seconds to take effect. The log and data views retain native artwork when the plugin cannot recognize their standard Qt delegates or resources.

The [layout preview](docs/previews/layout.png) uses sample folders and a simulated notification badge. The log preview uses simulated input icons. Both use actual Qt controls. See [Mod list and Active counter](docs/previews/mod-cells.png) and [secondary control samples](docs/previews/dialogs.png). The previews use synthetic records, simulated native icons and real Qt widgets. The dialog sheet combines controls from several windows.

The optional plugin restyles the Active count without altering its value. It draws two thin lines across visible separator rows, uses coral for update dates and lightens centered dark-red important entries such as Overwrite. The plugin recognizes the calendar and update star in ordinary Version cells. On collapsed separators it also replaces the update star and the downgrade warning. Other artwork retains MO2's rendering. Some marker backgrounds in those two icon cases may differ. Test a collapsed separator, version warnings, editing a name, toggling a mod, switching themes and the Active count in MO2. The native title bar stays in place. Microsoft documents the [dark window frame attribute](https://learn.microsoft.com/en-us/windows/win32/api/dwmapi/ne-dwmapi-dwmwindowattribute) from Windows 11 build 22000.

## Data icons

[Preview all 12 icons](docs/previews/data-icons.png)

The plugin classifies visible Data entries using their displayed extension and directory artwork. Empty directories use the shared folder image. Icons reflect expansion state. Unrecognized extensions and shortcuts use a document outline. No files are opened to determine their type.

To check this release in MO2, expand bin and compare an executable, DLL and configuration file. Check an empty folder, toggle Filter and inspect the first character of both enabled and disabled mod names.

## Document Conflict Filter 1.0.7

This optional plugin works independently of either theme. With MO2 closed, copy only `plugins/DocumentConflictFilter.py` to MO2's plugins folder. It needs the Python plugin loader. Restart MO2 and open a mod's Information → Conflicts. Check both General lists of conflicting files and the Advanced list. Leave the plugin out if you want unfiltered results.

The filter matches the final filename at any depth, ignoring case. It handles README, Read Me, LICENSE and LICENCE, including names such as readme_ru, ReadMe_English.md and LICENSE-MIT.txt. Every filename starting with `readme_` matches, regardless of extension. Other patterns accept extensionless files and common document formats only. Folder names alone never trigger the filter.

The same name rules cover CHANGELOG, CHANGES, HISTORY, MANIFESTO, ARCHITECTURE, CONTRIBUTING, AUTHORS, CREDITS, NOTES and TODO. Every `.md` and `.markdown` file is also skipped, as are `.git*` files (such as .gitignore and .gitkeep), `.editorconfig` and `.keep`.

The plugin automatically reads MO2's virtual file providers on startup, after F5, on profile switches and after installation, removal, priority or enabled-state changes. It waits for change bursts to settle, then processes directories in batches on the Qt event loop. One very large directory can still take longer than the batch target. Native markers may appear briefly during recalculation. There is no manual scan or idle polling.

For loose files, a document-only collision no longer draws a lightning icon or highlights the other mod's row. A shared script, texture or other game file still counts. The calculation includes intermediate priorities and redundant mods. Select several mods to check that a real conflict from any selection keeps the row highlighted.

The General tab's two conflict counters and their tooltips exclude documents. Searching the table leaves those totals unchanged. The separate nonconflicting file count remains native. The conflict column uses filtered tooltips and collapsed groups combine the remaining loose-file flags. When a documentation-only highlight is suppressed, the plugin covers its scrollbar mark and protects nearby real conflict and separator marks.

The positive Conflicted filter removes document-only matches by hiding rows in the view. It works alone and with And. MO2 evaluates inverted filters before the plugin sees the rows. Inverted and combined Or searches retain native matching when another criterion could apply. The native model, bulk commands, status totals and sorting still use the original conflicts. The plugin keeps native markers for detected archive winners and unknown winning providers. FileInfo does not identify every losing archive. No files or priorities are modified.

Run tools/test_document_conflicts.py with PyQt6 for simulated MO2 events and real Qt paint tests. Live MO2 2.5.2 verification is pending. For a live check, select a mod with a README-only collision, then one with an actual shared game file. Compare the lightning icons and row tints before and after F5.

## Development

Run tools/generate_assets.py, tools/toolbar.py, tools/columns.py, tools/data_icons.py and finally tools/zone.py with Pillow, then tools/preview.py and tools/check_layout.py and tools/check_dialogs.py with PySide6 Essentials on Windows. Run tools/check_zone.py, tools/test_tooltips.py and tools/test_columns.py separately with PyQt6. This uses a simulated mobase host and a real Qt cache. Live MO2 plugin loading is unverified.
