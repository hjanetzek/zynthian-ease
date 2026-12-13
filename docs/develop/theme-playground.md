# Theme playground

`desktop/theme_playground.sh` shows the Qt UI's real theme QML with **fake models**: no
zynthian, JACK or audio behind it. A sidebar changes the theme, layout (keypad / daw), screen
(launcher, mixer, chain control, arranger, notes), window size presets (800x480, 1280x800, the
Duet, a phone in landscape, ...), UI scale, the number of chains and pads, chain control's layout
and the scroll feel. The stage **reloads when a QML file changes**.

```sh
desktop/theme_playground.sh                                   # tk, the Duet's size
desktop/theme_playground.sh --theme slate --preset 3 --screen chain_control
# offscreen screenshot: parameters and QML properties set first
QT_QPA_PLATFORM=offscreen desktop/theme_playground.sh --theme enterprise --screen mixer \
    --layout daw --shot /tmp/mixer.png
```

It uses the system's python3 when that has PySide6, else `uv run` with PySide6 from PyPI. The
site's screenshots are made with it ([tools/screenshots.sh](https://github.com/hjanetzek/zynthian-ease/blob/main/tools/screenshots.sh)).

!!! note
    In the daw layout the playground draws a stand-in for the bottom bar (its height only).

More: [desktop.md, "The theme playground"](https://github.com/hjanetzek/zynthian-ui/blob/main/docs/desktop.md#the-theme-playground-desktoptheme_playgroundsh).
