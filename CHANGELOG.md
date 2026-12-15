# Change Log

All notable changes to the "netstack" extension will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## v0.2.0 - (2026-12-15)

### Added

- Netstack High Contrast, Netstack Red, Netstack Yellow and Netstack Blue themes
- `tools/build.py` generates every theme from `palette.json` (shared with the JetBrains theme) and checks contrast and colorblind separation first

### Changed

- The base theme is now labeled "Netstack Dark" (its id is still `netstack`, so existing settings keep working)
- Syntax colors use the tuned Netstack palette: slightly adjusted shades of the same red, magenta, cyan, orange, yellow and green
- Keywords are bold (operators are not) as a non-color cue

## v0.1.2 - (2024-12-19)

### Changed

- Title bar border is now transparent (from bright red)
- Tab background colors for active and inactive tabs have been swapped (lighter color == active tab)
- Variables & function args are now bright white (from dark blue)
- Gutter line numbers are orange (from red) and selected line number is now a brighter light blue
- Classes / constants colors have been swapped with the functions / methods (classes are now light blue; functions are purple)
- Variables and objects highlighted by the cursor now have a more transparent background and brighter yellow
- Highlighted code is more obviously selected, and inactive highlighted code is a tiny bit darker
- Editor suggest widget (the dropdown menu that helps autofill) background colors are now more transparent

## v0.1.1 - (2024-12-03)

### Changed

- Editor Tab border
- Editor Tab background
- Editor Tab foreground
- Variables / parameters / properties foreground
- Strings foreground

## v0.1.0 - (2024-12-03)

### Changed

- Editor foreground (imports & general text)
- Variables / parameters / properties foreground
- Numbers foreground
- Comments foreground
- Strings foreground
- Bump to minor version 0.1.0 from 0.0.3

## v0.0.3 - (2024-12-03)

### Changed

- Comments foreground color
- Strings foreground color

## v0.0.2 - (2024-12-03)

### Changed

- Editor foreground color
- Editor Group border
- Editor Indent guide color
- Editor Ruler foreground
- Editor Scrollbar
- Editor Notifications foreground
- Editor sidebar foreground
- Editor sidebar background
- Editor activity bar foreground
- Editor activity bar background
- Syntax Variable foreground
- Syntax Constants foreground

## v0.0.1 (2024-12-03)

- Initial release
