# Qt UI and themes

<span class="status experimental">experimental</span>

## What it is

A user interface for zynthian written with Qt Quick (QML), running beside upstream's Tk UI on the
same code: the same engines, chains, snapshots, configuration and controller drivers. You choose
the UI with `ZYNTHIAN_UI=qt` or `tk`. The Qt UI draws with the GPU, scales to any screen size
and has **themes**: the look changes, the layout and behaviour stay the same.

- **tk** (the default): looks like upstream's Tk UI on purpose (its colours, font and layout).
  It is the base every other theme starts from.
- **Slate**: a flat, dark design system with a palette of six role colours (red selection,
  green confirm, orange toggles, blue controls, purple MIDI). Its look is compatible with the
  Electra One controller's screen.
- **Enterprise**: pill-shaped keys with dark labels, coloured section bars and a curved frame
  whose colour tells the screen family.
- Also: classic, galactica and v4 (made for the 480x320 V4 display).

=== "tk"

    ![eDrumSynth's widget on the Duet, tk theme](../assets/screens/duet/tk-edrumsynth.webp)

=== "Slate"

    ![eDrumSynth's widget on the Duet, Slate theme (its MOD page)](../assets/screens/duet/slate-edrumsynth.webp)

=== "Enterprise"

    ![eDrumSynth's widget on the Duet, Enterprise theme, with the panel keys at the left](../assets/screens/duet/enterprise-edrumsynth.webp)

## How to use it

- Pick a theme in **Admin > Theme**, or set `ZYNTHIAN_QT_THEME` (for example `slate`).
- To try themes without zynthian running, use the
  [theme playground](../developers/theme-playground.md).
- Where to get the Qt UI: [Install & try](../install/index.md).

<span class="todo">TODO</span> A short list of what the Qt UI does that the Tk UI doesn't (and
the other way round).

## More

[qt-theming.md](https://github.com/hjanetzek/zynthian-ui/blob/main/docs/qt-theming.md), [qt-theme-slate.md](https://github.com/hjanetzek/zynthian-ui/blob/main/docs/qt-theme-slate.md),
[qt-port-plan.md](https://github.com/hjanetzek/zynthian-ui/blob/main/docs/qt-port-plan.md).
