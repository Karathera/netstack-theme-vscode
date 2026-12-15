# Netstack Theme (VSCode)

## About

[Netstack Theme VSCode extension](vscode:extension/euheimr.netstack) by [Euheimr](https://github.com/euheimr) is a full editor and syntax highlighting theme based on the video game [Cyberpunk 2077](https://www.cyberpunk.net/us/en/cyberpunk-2077) by [CD Projekt Red](https://www.cdprojektred.com). I'm a massive fan.

Colors for this theme were sampled from in-game screenshots.

If you prefer to preview the theme before installing, see: 
https://vscode.dev/editor/theme/euheimr.netstack/netstack

## Themes

![Netstack Dark, Red, Yellow, Blue and High Contrast side by side on Go code](netstack-themes.png)

- **Netstack Dark**: the original Netstack look.
- **Netstack Red**, **Netstack Yellow**, **Netstack Blue**: the same syntax colors on a tinted background, with the
  cursor, current line, selection, line numbers and active tab in the variant's color.
- **Netstack High Contrast**: pure black background, every syntax color at least 7:1 contrast.

Every syntax color is checked for contrast and for separation under red-green and blue-yellow color-vision
deficiency. Keywords are bold and comments italic, so token types don't rely on color alone.

### Install

[Visual Studio Marketplace](https://marketplace.visualstudio.com/items?itemName=euheimr.netstack) or the [VSCode direct link](vscode:extension/euheimr.netstack)

VSCode direct link will launch Visual Studio Code, if not opened already.

## Screenshots by Language

**!TODO**: Add screenshots of the following languages:

- [ ] .sh
- [ ] .bat
- [ ] C
- [ ] C++
- [ ] Go
- [ ] HTML
- [ ] Java
- [ ] JavaScript
- [ ] JSON
- [ ] Markdown
- [ ] Rust
- [ ] TypeScript


## Development

- [Edit Theme](https://themes.vscode.one/theme/euheimr/7JmMw8T6)
- [Manage extensions](https://marketplace.visualstudio.com/manage)

Theme files in `themes/` are generated; don't edit them by hand.

1. Change colors in the JetBrains repo's `palette.json`, then `python3 tools/sync_palette.py` here
   (copies the palette, its checks and `netstack-themes.png`)
2. Per-language rules live in `templates/netstack.template.json` (colors are `{{role}}` placeholders)
3. `python3 tools/build.py` regenerates all five themes; it stops without writing if a color fails a check
4. `python3 -m pytest -q` (needs `pytest`)
5. Increment `version` in `package.json` and add a `CHANGELOG.md` entry
6. `vsce package` to create a new `VSIX` extension package
7. `vsce publish` to https://marketplace.visualstudio.com/items?itemName=euheimr.netstack via Azure DevOps


## Reference

- [Publishing VSCode Themes](https://themes.vscode.one/faq/publishing-theme/)
- [VSCode extension manifest](https://code.visualstudio.com/api/references/extension-manifest)
