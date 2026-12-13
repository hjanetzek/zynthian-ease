# zynthian-ease

The source of <https://hjanetzek.github.io/zynthian-ease/>: user-facing documentation of an
**unofficial** fork / port of [zynthian](https://zynthian.org) (the Qt Quick UI and its
features, installing on Nura, Arch Linux, ZynthianOS and desktops, developer tools,
uniwidgets). Built with MkDocs and Material for MkDocs, deployed to GitHub Pages by
`.github/workflows/pages.yml` on every push to `main`.

## Build and preview locally

With [uv](https://docs.astral.sh/uv/) (nothing to install in the repository):

```sh
uv run --no-project --with-requirements requirements.txt mkdocs serve      # http://127.0.0.1:8000
uv run --no-project --with-requirements requirements.txt mkdocs build --strict
```

`uv run --with mkdocs-material mkdocs serve` works too (the newest versions instead of the pinned
ones). CI builds with `--strict`: a broken link or a page missing from the nav fails the build.
Versions are pinned in `requirements.txt` (compiled from `requirements.in`:
`uv pip compile --python-version 3.12 requirements.in -o requirements.txt`).

GitHub Pages must be set to "GitHub Actions" as its source (Settings > Pages).

## Screenshots

`tools/screenshots.sh [ZYNTHIAN_UI_CHECKOUT]` regenerates `docs/assets/screens/*.png` from
zynthian-ui's theme playground, offscreen (fake data, no zynthian running), at the Duet's
1280x800 logical size, reduced to 256 colours (ImageMagick). The list is in the script
(Enterprise, tk and Slate: mixer and launcher in the touch DAW layout, chain control with the
chain pane, Chain Options in the control pane; the Grid layout, the keypad layout, the
arranger). Default checkout: `../zynthian-ui`. Commit the PNGs it changes.

The playground draws only a stand-in for the touch DAW layout's bottom bar (cut off by the
script). Pictures of the real bar are curated QEMU VM screenshots in `docs/assets/screens/vm/`,
listed with their source and date in `tools/vm-shots.txt`; replace them by hand when the bar
changes.

## Look

The site follows the Qt UI's **Enterprise** theme (zynthian-ui `zynqt/qml/+enterprise/Theme.qml`):
its palette tokens as CSS variables, pill keys with dark labels as the tabs, the mauve frame
(the elbow) as the header bar and the navigation's column, section pills before the headings,
and its narrow typeface Antonio (SIL OFL) for headings, with Barlow for text and JetBrains Mono
for code, all from Google Fonts with system fallbacks (`docs/stylesheets/extra.css`). **Dark is
the default**; the light scheme (the toggle in the header) keeps the bars and uses darker
accents for contrast. Only the theme's own colours and shapes: no franchise names, logos or
artwork.

## Content rules

- **Unofficial.** Say clearly that this is a fork building on zynthian; credit and link
  [zynthian.org](https://zynthian.org) and [github.com/zynthian](https://github.com/zynthian). No
  zynthian logo or imitation of its branding. Discussion happens on
  [discourse.zynthian.org](https://discourse.zynthian.org).
- **Neutral names**: the **Slate** theme, the **Grid** layout, the **Lua Sources** engine.
  Electra One appears only as a compatibility note.
- **No private data**: no personal names, e-mail addresses, host names, private notes or test
  results; screenshots only from the theme playground or from test VMs with demo content.
- Write for users: what it is, how to use it, its status (experimental / stable). Link to the
  developer docs in the zynthian-ui fork for depth. Unclear facts get a TODO, not a guess;
  untested steps are marked as such.
