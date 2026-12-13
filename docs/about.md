# About

## What this is

zynthian-ease is the documentation of a personal fork of [zynthian](https://zynthian.org). The
fork adds a Qt Quick user interface next to zynthian's Tk UI, runs zynthian on more systems
(Nura / postmarketOS devices, Arch Linux desktops, ZynthianOS on a Raspberry Pi) and adds
developer tools. Most of it is work in progress; each feature page says whether it is
experimental or stable.

## Relation to upstream

- **zynthian** is made by the zynthian team and community:
  [zynthian.org](https://zynthian.org), source code at
  [github.com/zynthian](https://github.com/zynthian). This fork follows upstream's development
  branch and is rebased onto it regularly ([the strand model](developers/strands.md)).
- This site and the fork are **not official** and not supported by the zynthian team. Please
  don't report problems with the fork to upstream as zynthian bugs; when you ask about
  something on the forum, say that you run the fork.
- Fixes that concern upstream zynthian are offered upstream as separate changes.
- Names: features here have neutral names (the **Slate** theme, the **Grid** layout, the
  **Lua Sources** engine). Where something is compatible with a commercial product (Slate's
  look and the Grid layout follow the Electra One controller's screen; Lua Sources plays
  Electra One presets), that is a compatibility note, not an affiliation.

## Where to discuss

The place for discussion is zynthian's forum,
[discourse.zynthian.org](https://discourse.zynthian.org). Issues with the fork itself can go to
the fork's repositories below.

## Repositories

| Repository | What |
|---|---|
| [hjanetzek/zynthian-ui](https://github.com/hjanetzek/zynthian-ui) | the fork of zynthian-ui: the Qt UI, the desktop port, the developer docs (`docs/`) |
| [hjanetzek/uniwidgets](https://github.com/hjanetzek/uniwidgets) | the widget library for zynthian's Tk and Qt UIs |
| [hjanetzek/nura-builds](https://github.com/hjanetzek/nura-builds) | Nura (postmarketOS) packages and images, built on GitHub Actions |
| [hjanetzek/arch-builds](https://github.com/hjanetzek/arch-builds) | Arch Linux packages (x86_64, aarch64), built on GitHub Actions |
| [hjanetzek/zynthian-ease](https://github.com/hjanetzek/zynthian-ease) | this site |
| [github.com/zynthian](https://github.com/zynthian) | upstream zynthian |

## This site

Built with [MkDocs](https://www.mkdocs.org) and [Material for MkDocs](https://squidfunk.github.io/mkdocs-material/).
Its look follows the Qt UI's Enterprise theme (its colours and bar shapes; the
[Antonio](https://fonts.google.com/specimen/Antonio) typeface, SIL Open Font License).
Screenshots come from the Qt UI's theme playground (fake data) and from test VMs.
