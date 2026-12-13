# Grid layout and modulation

<span class="status experimental">experimental</span>

## What it is

**Grid** is a layout of chain control: a processor's controllers as pages of 6 columns x 6 rows,
in coloured groups, next to the familiar 4-controller layout. A row of controls is active at a
time; with a V4 / V5 kit the four knobs take its columns in two steps, otherwise the whole row
is selected. The layout is compatible with the Electra One controller's page layout.

**Modulation** lets a source (a built-in LFO, a MIDI CC, a [Lua Sources](lua-sources.md)
script's output) move a controller's value around its base value without changing it: the base
is what you set, see and save.

![Chain control in the Grid layout](../assets/screens/enterprise-grid.png)

## How to use it

- Choose it in **Admin > Chain Control Layout > Grid**.
- <span class="todo">TODO</span> How to add a modulation binding from the UI (the learn flow).

## More

[qt-grid-layout.md](https://github.com/hjanetzek/zynthian-ui/blob/main/docs/qt-grid-layout.md), [modulation.md](https://github.com/hjanetzek/zynthian-ui/blob/main/docs/modulation.md),
[qt-control-grid.md](https://github.com/hjanetzek/zynthian-ui/blob/main/docs/qt-control-grid.md).
