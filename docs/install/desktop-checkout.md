# Desktop from a checkout

<span class="status experimental">experimental</span>

Run the fork's Qt UI from a git checkout on a Linux desktop, for trying changes or developing.
The usual way runs the checkout's Python on the **packaged runtime** (the native libraries,
jalv, data, engines from the [Arch](arch.md) or [Nura](nura.md) packages): nothing to build.

## Get the code

```sh
git clone https://github.com/hjanetzek/zynthian-ui
git clone https://github.com/zynthian/zyncoder        # next to it: zynthian-ui's zyncoder link
cd zynthian-ui
```

<span class="todo">TODO</span> Confirm which zyncoder matches the fork's main branch: upstream's,
or the fork [hjanetzek/zyncoder](https://github.com/hjanetzek/zyncoder) (its `nura` branch).

## Run it

```sh
desktop/run_checkout.sh                      # the Qt UI in a window, 960x600
desktop/run_checkout.sh --size kiosk         # 1280x800
desktop/run_checkout.sh --fullscreen         # full screen, no decorations
desktop/run_checkout.sh --theme slate        # a theme, whatever Admin > Theme says
desktop/run_checkout.sh --layout daw         # the touch DAW layout
desktop/run_checkout.sh --headless           # no window (headless compositor; screenshots)
desktop/run_checkout.sh --help
```

Stop it with Ctrl+C or Power > Exit in the UI. Only one zynthian runs at a time: it uses your
normal configuration (`~/.config/zynthian`) and data (`~/.local/share/zynthian`).

**Screen scaling keys**: Ctrl+Plus / Ctrl+Minus make the UI larger or smaller, Ctrl+0 goes back.

## Your own native libraries and widgets

When you change C code (zynlibs, zyncoder), build the libraries in the checkouts and use them
instead of the packaged ones:

```sh
(cd zynlibs && ./build.sh) && (cd ../zyncoder && ./build.sh)
desktop/run_checkout.sh --native checkout
```

With `--native package` (the default) the packaged libraries are used; the start warns when the
checkout calls functions they don't have yet (rebuild, or update the packages).

`--widgets checkout` uses a [uniwidgets](../uniwidgets/index.md) checkout next to this one (the
default when there is one), `--widgets package` the installed package.

## Without packages

On a system without zynthian packages, `desktop/setup_desktop.sh` builds everything from the
checkouts next to this one (zyncoder, zynthian-sys, zynthian-data, zynthian-help, zynthian's
jalv) into a venv in your home. *Untested here beyond the developer's machines.*

## Back to upstream

The checkout doesn't change the installed system; use upstream's
[zynthian-ui](https://github.com/zynthian/zynthian-ui) checkout the same way to compare.

## More

[desktop.md](https://github.com/hjanetzek/zynthian-ui/blob/main/docs/desktop.md) (all options,
what comes from where, headless previews, source mode, the theme playground).
