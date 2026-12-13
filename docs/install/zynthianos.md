# Try it on ZynthianOS

<span class="status experimental">experimental</span>

A script switches an existing ZynthianOS install (zynthian's official Raspberry Pi image) to the
fork's zynthian-ui. The fork runs **both UIs**: the Qt UI and upstream's Tk UI, from the same
code. Everything else (zyncoder, the system, webconf, plugins, your data) stays upstream's.

!!! danger "Make a copy of your SD card first: there is no undo"
    Image the card (Raspberry Pi Imager, `dd`, Win32 Disk Imager) or clone it, and download
    webconf's Backup. **To go back, write the copy back.** Snapshots saved with the fork may use
    a newer snapshot format than upstream's stable release reads.

## Requirements

- **64-bit ZynthianOS** (arm64; a Raspberry Pi 4 or 5). 32-bit images are not supported (no
  PySide6 for 32-bit ARM); the script stops and changes nothing.
- **Up to date**: update first in webconf (Admin > Software > Update).
- About 800 MB free, a network connection, a few minutes.

## Switch

On the zynthian, as root over SSH:

```sh
curl -fLO https://raw.githubusercontent.com/hjanetzek/zynthian-ui/testing/tools/zynthianos-try-qt.sh
less zynthianos-try-qt.sh                        # read it first
bash zynthianos-try-qt.sh status
bash zynthianos-try-qt.sh switch --dry-run       # shows the steps, changes nothing
bash zynthianos-try-qt.sh switch                 # the newest work; --stable: the fork's main branch
```

| Command | What it does |
|---|---|
| `status` | which code and UI are running |
| `switch` | switches to the fork (again: updates it) |
| `ui qt` / `ui tk` | which UI the next start runs, same code; restarts zynthian |

Tested in a QEMU VM with the official image and on a Raspberry Pi 4 with a V4 kit (encoders,
switches and chains work in the Qt UI); not yet on every kit.

## Back to upstream

- Write your SD card copy back (the safe way), or
- run webconf's software update on a stable system: it moves zynthian-ui back to upstream's
  newest release and the Tk UI. `bash zynthianos-try-qt.sh status` tells you where you are.

When you report a problem on the zynthian forum, say that you run the fork, or go back to your
SD card copy first.

## More

[try-qt-port-on-zynthianos.md](https://github.com/hjanetzek/zynthian-ui/blob/main/docs/try-qt-port-on-zynthianos.md)
(everything the script changes, webconf's update and branches, test notes).
