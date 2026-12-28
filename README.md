# Least Privilege

A minimal greyscale Obsidian theme for security notes and code. Every element gets only the emphasis it needs: colour is reserved for critical things, and icon details stay in the background.

![Dark](screenshots/dark.png)

![Light](screenshots/light.png)

## What makes it different

- **One colour.** The interface, links and code are grey. Only critical callouts, errors and unencrypted `http://` links (in reading view) turn red.
- **Two-tone icons.** The shape is bright and the details are dimmed, so you see what an icon is before you see what is inside it. Rare and plugin icons get matching strokes and corners.
- **Unix icons, if you want them.** Turn on an option and delete becomes `rm`, copy becomes `cp`, move becomes `mv` and the file explorer becomes `~/`.
- **Offline.** Fonts and icons are embedded, so the theme makes no network requests.

![Two-tone icons](screenshots/icons-two-tone.png)

![Unix icons](screenshots/icons-unix.png)

## Callouts and note classes

Use `[!critical]`, `[!high]`, `[!medium]` and `[!low]` for findings, `[!flag]` for CTF flags and `[!ioc]` for indicators. The standard callouts work too.

Add these to the `cssclasses` property of a note:

| Class | Effect |
| ----- | ------ |
| `redact` | Covers every `==highlight==` until you hover it or edit that line |
| `tlp-red`, `tlp-amber-strict`, `tlp-amber`, `tlp-green`, `tlp-clear` | Shows the TLP 2.0 label in the note header |

**Redaction is cosmetic.** The text stays readable in the Markdown file, in search and in exported PDFs. Do not use it to protect secrets. TLP labels only show inside Obsidian and do not use the official TLP colours.

## Options

With the [Style Settings](https://github.com/mgmeyers/obsidian-style-settings) plugin you can switch to the Unix icons or the default Obsidian ones, use monospace prose, dim the sidebars, redact highlights in every note, or turn off the `http://` flag.

## Installation

Copy `manifest.json` and `theme.css` to `<vault>/.obsidian/themes/Least Privilege/`, then pick the theme in Settings → Appearance.

## Development

Styles live in `src/theme.css`. Two-tone icons are in `src/icons-two-tone.txt` as `class names | main stroke | detail stroke | main fill | detail fill` on an 18×18 grid. Unix icons are in `src/icons-unix.txt` as `class names | text`. Run `pip install fonttools brotli` once, then `python3 build.py` to write `theme.css`.

## License

MIT. JetBrains Mono is included under the SIL Open Font License 1.1, see `src/fonts/OFL.txt`.
