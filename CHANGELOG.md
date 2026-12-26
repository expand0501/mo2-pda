# Changelog

## 1.0.7

Document Conflict Filter now also skips changelogs, manifesto, architecture, credits, notes and similar files, every Markdown file, and repository files such as .gitignore, .gitattributes and .gitkeep. The stylesheets (apart from the version header), PNG assets and PDA Column Icons are unchanged.

## 1.0.6

Checkboxes under the cursor are now easy to tell apart. A disabled item shows a grey lamp instead of a half-lit yellow one, and an enabled item shows a brighter lamp with a lit frame. This applies to mods, plugins, menus and dialogs in both theme variants. Both Python plugins are unchanged.

## 1.0.5

Document Conflict Filter no longer triggers MO2's "onModStateChanged is deprecated" warning at startup. Filtering is unchanged. The stylesheets, PNG assets and PDA Column Icons are unchanged.

## 1.0.4

The download is now named MO2_PDA_theme_by_Expand. The theme names in MO2's settings and the file names are unchanged, so the selected theme is kept.

PDA Column Icons now shows the theme's update star, and its downgrade warning, on collapsed separators. MO2's orange icon appeared there before. The stylesheets, PNG assets and Document Conflict Filter are unchanged.

## 1.0.3

PDA by Expand uses the globe and gear. PDA by Expand - Zone uses the satellite dish and gas mask. Expand tested this version in MO2.

Both theme variants now use the And/Or lamp textures for all radio buttons. Dialog group titles sit inside a continuous top border. Plugins and PNG assets are unchanged.

To verify in MO2, open the PDA Expanded installer at HD Map. Switch the Meadow and global map choices independently. Check that only one lamp per group lights up and that each frame runs above its title.

## 1.0.0

First stable release of both toolbar variants, PDA Column Icons and Document Conflict Filter for MO2 2.5.2. The theme and both optional plugins now share version 1.0.0. See README for installation and conflict filtering limitations.

## 0.3.1 beta

Both stylesheets and PDA Column Icons now use one 2 px selection stripe at the viewport edge. Without the plugin, the grey row selection remains. Document Conflict Filter and PNG assets are unchanged.

## 0.3.0 beta

Both themes add And/Or lamps and a matching Downloads panel. PDA Column Icons styles missing metadata, status text and column widths. Document Conflict Filter adds conflict counters, tooltips, collapsed group icons and highlights, scrollbar suppression and positive Conflicted filtering. See README for native filtering limits.

## Document Conflict Filter 0.2.0 beta

Added automatic lightning icons and selection highlighting for loose-file conflicts. Uses MO2 refresh and mod events, with no manual action or background polling. The theme remains 0.2.4 beta.

## 0.2.4 beta

Aligned the row bands with the scrollbar and made inline renaming legible. Removed redundant pane borders, hid the Filters divider while retaining resizing, matched Clear and Edit heights and restored search field top edges. The serial uses the tab angle. The optional icon plugin softens Data provider reds, version greens and the clear-filter outline.

## 0.2.3 beta

Removed the line beneath the main tabs in both stylesheets. The plugin and assets remain at 0.2.2.

## 0.2.2 beta

Added a separate Zone toolbar with 11 original icons and active states. Both styles use a compact Profile strip and flatter Data tabs. The plugin supports both stylesheet names and centers the Active count in warm yellow monospace digits. Update stylesheets and plugin together.

## 0.2.1 beta

Plugin-only update for 0.2.0 installations. Content hover popups use 22 px PDA images while retaining MO2 labels and order. Unknown image sources keep the original markup.

## 0.2.0 beta

Hid the main vertical divider and retained its resize handle. Replaced the separate funnel and text arrow with one reversible Filter icon. The plugin extends separator rules across the visible list and softens update dates to coral. Row height and Data Refresh are unchanged. Update the stylesheet, assets and plugin together.

## 0.1.9

Restored 18 px indicator geometry and shifted the LED three pixels left to preserve the label area. Only the QSS changed at runtime.

## 0.1.8

Toolbar icons are 26 px. The mod-specific LED assets reserve four pixels after the lens. Content spacing, off and disabled LED artwork, and notification badge placement are unchanged. Updated selected rows, tab glow, Settings labels, Profiles, executable tools, Nexus actions and context menus.

The plugin adds a numeric Active readout, muted red for centered important entries, hairline borders on separator labels and calendar/star replacements on ordinary version cells. Install both stylesheet entries and the updated plugin. No title bar changes.

## 0.1.7

Removed the indicator margin associated with clipped mod names. Reserved space for both Filter chevrons. Increased the notification triangle and reduced tooltip padding. Added 12 Data icons covering open and closed folders, nine file families and a generic document. Folder detection now recognizes the shared directory artwork for empty folders. The native Overwrite color is unchanged.

Update the QSS, PDA-Expand and plugins/PDAColumnIcons.py together.

## 0.1.6

Updated Run, Shortcut, Refresh and Filter buttons. Kept the compact toolbar, separated dropdown arrows and reserved notification badge space. Softened the selected tab and serial plate, brightened headers and added LED and content spacing. The optional plugin now handles standard Data folders, compact filters, four log icons and three API quota colors. Refresh both stylesheet entries and plugins/PDAColumnIcons.py.

## 0.1.5

Shorter toolbar and new options, folders, restore and backup icons. Column icons require plugins/PDAColumnIcons.py alongside the updated theme assets. The plugin itself remains at 0.1.3.

## 0.1.4

Slimmer toolbar, inset main tabs and divider below the Active counter. Redundant now uses a gray bolt. Update the QSS and PDA-Expand/pda-emblem_conflict_redundant.png. The 0.1.3 plugin is unchanged.

## 0.1.3

Added 9 conflict, 7 flag and 7 Anomaly content glyphs, an optional PyQt6 cache plugin and an isolated test. Update the stylesheet and its asset folder together, then add the plugin for column icons.

## 0.1.2

Added PDA panel icons for 11 toolbar actions, with separate normal and active images. Update both the stylesheet and the PDA-Expand folder.

## 0.1.1

Moved the serial plate above the toolbar actions and tightened column headers to fit Conflicts at 56 px. Only the QSS needs replacing for this update.

## 0.1.0

Initial graphite theme with square yellow indicators, angled tabs, a serial plate, outlined panels, filters, grip scrollbars, menu and tooltip styling, and segmented progress. Includes offscreen preview tooling and concept artwork for conflict indicators.
