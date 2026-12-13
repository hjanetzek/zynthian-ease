# Writing themes

A theme changes the Qt UI's **look**, never its behaviour: the layout and behaviour are the
**tk** theme's in every theme. New themes start from tk.

- **Tokens**: `Theme.qml` in a theme directory (`zynqt/qml/+<theme>/`) sets values (colours,
  sizes, fonts, shapes) on `ThemeBase.qml`, which declares all of them.
- **Components**: a theme can replace a component by putting a file of the same name in its
  directory (Qt's file selectors), e.g. `+slate/ChainPaneItem.qml`.
- **Setups**, from quick to final: the [theme playground](theme-playground.md) and the offscreen
  preview for a component, a desktop preview for whole screens, a [QEMU VM](vms.md) side by side
  with the Tk UI, then a device with hot reload ([sync_ui.sh](sync-ui.md) `-q`).

<span class="todo">TODO</span> A minimal example theme (a `Theme.qml` with a few tokens) and how
to register it in Admin > Theme.

More: [qt-theming.md](https://github.com/hjanetzek/zynthian-ui/blob/main/docs/qt-theming.md) (tokens, directories, components, screen scaling,
finger size), [qt-theme-development.md](https://github.com/hjanetzek/zynthian-ui/blob/main/docs/qt-theme-development.md) (the workflow),
[qt-theme-slate.md](https://github.com/hjanetzek/zynthian-ui/blob/main/docs/qt-theme-slate.md) (a theme's design system as an example).
