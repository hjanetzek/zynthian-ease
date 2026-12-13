# uniwidgets

<span class="status experimental">experimental</span>

**One widget definition for zynthian's Tk and Qt UIs.** A plugin's widget (the graphical page
next to its controllers) is written once, as a *declaration*: one Python file in a
`zyngui:widget` bundle that imports only `uniwidgets`. In upstream zynthian (Tk) it becomes a
normal Tk widget; in the Qt UI it is drawn natively in QML and follows the theme.

- **The library** (`import uniwidgets as zw`): rows, columns, sections and components bound to
  the plugin's controls by symbol; knobs, tabs, navigation, value text, monitors, gestures and
  layout are written once, in the core.
- **Declarations** included: KR-106, eDrumSynth, the AMYX DSP plugins; Eka Q-4 as an example.
- **The shim**: existing third-party Tk widgets run in the Qt UI without porting.
- **The runner** (`python -m uniwidgets.standalone`): a plugin's widget as a desktop app, the
  plugin in jalv on JACK, without zynthian.

The Qt UI uses it for plugin widgets; from a checkout, `desktop/run_checkout.sh --widgets
checkout` picks up a uniwidgets checkout next to zynthian-ui
([Desktop from a checkout](../install/desktop-checkout.md)).

Screenshots (KR-106 and eDrumSynth in Tk and Qt), the API and how to write a widget:
**[github.com/hjanetzek/uniwidgets](https://github.com/hjanetzek/uniwidgets)**
([API](https://github.com/hjanetzek/uniwidgets/blob/main/docs/api.md),
[design](https://github.com/hjanetzek/uniwidgets/blob/main/docs/widget-library-design.md),
[runner](https://github.com/hjanetzek/uniwidgets/blob/main/docs/runner.md)).

State: API 0.x (until it is frozen), a separate package, GPL-3.0-or-later.
