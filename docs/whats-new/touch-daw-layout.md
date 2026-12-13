# Touch DAW layout

<span class="status experimental">experimental</span>

## What it is

The touch DAW layout is a frame for the Qt UI made for **touchscreens without a zynthian kit**:
tablets, touchscreen laptops, a desktop window you use with the mouse. The screens are the same
as in the default (keypad) layout; what changes is what sits around them and how some of them
open:

- **One bar along the bottom** with the buttons a kit has as keys: back, the main screens,
  options, ALT, tempo, transport, main menu and help, and in the middle the shown screen's own
  actions.
- **Options lists open as side sheets** over the screen you came from, instead of replacing it.
- **Chain control gets the chain pane**: the chain's processors in a column on the left, and
  its menus open beside it, in the control pane ([Chain pane and control pane](chain-pane.md)).

The default layout, **Keypad**, stays as it was: it is the one for the kits (V4, V5, Z2) and
for the docked touch keypad.

=== "Enterprise"

    ![Chain control in the touch DAW layout, Enterprise theme](../assets/screens/vm/enterprise-chain-pane.png)

=== "tk"

    ![The mixer in the touch DAW layout, tk theme](../assets/screens/vm/tk-mixer.png)

=== "Slate"

    ![The launcher (pads) in the touch DAW layout, Slate theme](../assets/screens/vm/slate-launcher.png)

!!! info "About these screenshots"
    Taken in a test VM with zynthian's demo content, at 1280x800. In the Enterprise and tk
    ones the options button is still drawn as **•••**; current builds label it **OPT**, as the
    Slate launcher shows. Some show the VM's mouse pointer.

## Switching it on

Pick one:

- **In the UI**: Admin > **Layout** > **Touch DAW**. It applies at once (no restart) and is
  remembered. Admin > Layout > **Keypad** goes back.
- **In the configuration**: `ZYNTHIAN_QT_LAYOUT=daw` in zynthian's environment
  (`zynthian_envars.sh`, which is where Admin saves the choice; or the session's
  `/etc/default/zynthian`). A choice saved from Admin wins over the session's.
- **From a checkout on a desktop**: `desktop/run_checkout.sh --layout daw` (this wins over both;
  see [Desktop from a checkout](../install/desktop-checkout.md)).

The layout is not chosen automatically yet: a tablet starts in the Keypad layout until you
switch.

## The bottom bar

```
← | MIXER | CHAIN | STEP | ZS3 | (screen actions) |  gap  | OPT | ALT | TEMPO | ● | ■ | ▶ | ≡ | ⓘ
```

| Button | Tap | Long press |
|---|---|---|
| **←** | back one step (the kit's BACK key) | back to the start |
| **MIXER** | the mixer; on the mixer: the launcher (pads), labelled **PADS** there, and back | |
| **CHAIN** | chain control; there: presets and banks (labelled **PRESET** / **BANK**) | |
| **STEP** | the step sequencer (pattern editor); again: the arranger | |
| **ZS3** | the ZS3 list; there: the snapshots (labelled **SNAP**) | |
| *screen actions* | up to four buttons of the shown screen (below), then **MORE** | per action |
| **OPT** | the shown screen's options (the main menu where it has none) | |
| **ALT** | ALT mode on / off | |
| **TEMPO** | the tempo screen (the button shows the BPM) | |
| **● ■ ▶** | record, stop, play | **■**: all notes off |
| **≡** | the main menu | |
| **ⓘ** | help | |

- A **lit** button shows where you are (MIXER on the mixer and launcher, CHAIN on chain
  control and its presets, ...) or what is on (ALT, recording, playing), as the kit's LEDs do.
- **← is grey** and does nothing when there is nowhere to go back to (on the mixer, for
  example). It keeps its place, so the other buttons never move.
- The **gap** in the middle separates the screen's buttons (left) from the ones that are the same
  everywhere (right).

### When the bar gets narrow

On a narrow window, or with [screen scaling](scaling.md) above 100 %, the buttons get narrower
first. When that's not enough, the less needed ones move into the middle area, in this order:
ALT first, then TEMPO and ⓘ, then ●, then STEP, ZS3, ■ and ▶. **←, MIXER, CHAIN, OPT and ≡
always stay.** Whatever doesn't fit in the middle area goes under **MORE**, which opens a list of
the rest.

On a 1280x800 screen at 100 % everything fits; at 150 % ALT, TEMPO and ⓘ move to the middle; at
200 % ● goes too and the middle area is a single MORE button.

## Screen actions

The middle of the bar shows what the shown screen offers beyond the fixed buttons: mostly what
a kit reaches with a knob press or a key combination and touch couldn't reach before.

| Screen | Buttons |
|---|---|
| Mixer | **ADD** chain, **MOVE** chain, **CHAINS** (the chain manager), **ALSA** mixer |
| Launcher (pads) | **COPY**, **PASTE**, **ADD** chain, **MOVE** chain, **CHAINS** |
| Step sequencer | **↺ ↻** undo / redo (hold: all), **CC / NOTES**, **CC#**, **SELECT** a block, then **COPY CUT DEL**; **EDIT** and **◀ ▶ − +** to change a note's or a block's parameters |
| Arranger | zoom out / in, **IMPORT** a MIDI file as a song, **SONG** |

More than four: the fourth slot becomes **MORE** with the rest in a list.

![The step sequencer in block select mode, with its actions in the bar](../assets/screens/vm/tk-pattern-select.png)

### Pads: copy and paste by touch

On the launcher a tap on a pad starts or stops it, so COPY and PASTE work as modes:

- Tap **COPY**, then the pad to copy. The top bar says "Tap the pad to copy (clipboard 1)".
- Tap **PASTE**, then every pad that should get the copy; tap PASTE again (or ←) to stop.
- Or **hold** COPY or PASTE and tap pads with another finger: the mode ends when you let go.
- A **long press** on COPY or PASTE uses the second clipboard (COPY 2 / PASTE 2).

Patterns copied on the pads paste in the step sequencer and back.

![COPY armed on the launcher, the hint in the top bar](../assets/screens/vm/slate-launcher-copy.png)

**Long press a pad** (half a second; a ring fills while you hold) to open its sheet: edit the
pattern or clip, copy, paste, clear, length, rename, and the sequence options.

![A pad's sheet](../assets/screens/vm/tk-pad-sheet.png)

## Sheets

Options lists (a screen's options, Admin's choices, a preset's options, ...) open as a **side
sheet** on the right, over the screen they belong to, which stays visible.

To close a sheet: tap outside it, tap its **✕**, swipe it to the right, or press **←**. Choosing
an entry closes it as usual.

## Chain control: the chain pane

In this layout chain control has a column on the left, the **chain pane**: the chain's MIDI
input, processors, mixer and outputs as slim rows. Tap a processor for its pages, long press it
for its options; Chain Options, MIDI and audio input / output open their menus beside the pane,
in the **control pane**, instead of full screen. At the bottom, **‹** and **›** step to the
previous and next chain and **≡** lists all chains.

The pane is shown or hidden with the **view button**, the first button at the top left, in
front of the title; the choice is remembered. Details: [Chain pane and control pane](chain-pane.md).

![Chain Options in the control pane, next to the chain pane](../assets/screens/vm/enterprise-chain-options.png)

## The view button

A screen can put a button at the top left, in front of the title, to switch what it shows. In
this layout:

- **Chain control**: the chain pane's toggle (lit while the pane shows).
- **A plugin page with a widget**: **widget ⇄ controllers**, to switch between the plugin's
  widget and its controllers. In this layout it replaces the widget's own strips.

## Status and limits

- **Experimental**: tested in VMs and on a 10" tablet; expect changes.
- Landscape only; no phone or portrait layout yet.
- Not chosen automatically for touch devices yet.
- Only options lists are sheets so far; other menus (bank / preset browsers) are full screens.
- More screens will get actions in the bar (chain control, ZS3, the chain manager, the audio
  player).

## Going deeper

The developer docs in the zynthian-ui fork:
[qt-layout-modes.md](https://github.com/hjanetzek/zynthian-ui/blob/main/docs/qt-layout-modes.md)
(the layout, sheets, chain pane, theming, tests, roadmap) and
[qt-daw-actions.md](https://github.com/hjanetzek/zynthian-ui/blob/main/docs/qt-daw-actions.md)
(every screen action, compared with the kit).
