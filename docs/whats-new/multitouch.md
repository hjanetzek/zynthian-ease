# Multitouch

<span class="status experimental">experimental</span>

## What it is

On a multitouch screen the Qt UI takes several fingers at once, so zynthian plays like an
instrument rather than a menu:

- **Chords** on a plugin widget's keys: four fingers hold a chord on FM1Player's own widget on
  the Lenovo Duet below.
- A **fader held** while another one moves, two knobs of a Grid widget turned together, a
  finger resting on a widget while another one turns its knob **fine**.
- **Pinch** to zoom the step sequencer and the arranger.
- **Hold COPY or PASTE** and tap pads with another finger
  ([pads by touch](pads-by-touch.md)).

![The Qt UI on a Lenovo Duet tablet, Enterprise theme: four fingers hold a chord on FM1Player's own widget](../assets/screens/duet/enterprise-fm1player.webp)

Many touch screens can't do that: the resistive or single-touch screens of many kits, or a
mouse on a desktop. The UI knows which kind it runs on and then offers **single-touch ways**
for what needs two fingers. On a multitouch screen nothing changes.

| With several fingers | With one finger (or a mouse) |
|---|---|
| fine knob turns on a Grid widget: a second finger rests on the widget | hold still for half a second, then drag |
| pinch zoom in the step sequencer | **zoom out / in** buttons in the bar (under MORE when the bar is full) |
| hold COPY / PASTE and tap pads | tap COPY / PASTE to arm the mode, then tap pads (as before) |
| chords on a widget's keys | <span class="todo">TODO</span> keys that latch (planned in uniwidgets) |

## How to use it

- **Admin > Screen > Multitouch**: **Auto** (the default) asks the touchscreen and shows what it
  found, e.g. *Auto (on: multitouch screen ...)*; **On** and **Off** override it. Applied at
  once and saved (`ZYNTHIAN_UI_MULTITOUCH`: `auto`, `on` or `off`).
- Auto detects a multitouch screen from the system's input devices: the Duet's, the official 7"
  display and most capacitive panels are; resistive screens and a mouse aren't. Set it by hand
  if the guess is wrong (a screen plugged in later is found when the Admin list opens).
- Together with **Touch Size** ([screen scaling and finger size](scaling.md)) these are the
  touch settings: how large a finger is, and how many there are.

## More

[qt-touch.md](https://github.com/hjanetzek/zynthian-ui/blob/main/docs/qt-touch.md): the detection,
where the UI uses several fingers, and the plans for widgets.
