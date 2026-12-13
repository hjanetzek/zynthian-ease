# sync_ui.sh

`tools/sync_ui.sh` copies a checkout's Python and QML into the zynthian-ui installed on a device
(or a QEMU VM with `-V`), for testing changes without building packages.

```sh
tools/sync_ui.sh -H mydevice.local -R    # copy, then restart only zynthian (RESTART_UI)
tools/sync_ui.sh -V -R                   # the same for the QEMU VM
tools/sync_ui.sh -q                      # QML only, no restart (with QML live preview)
tools/sync_ui.sh -n                      # dry run: list what would be copied
```

- `-R` restarts zynthian inside the running session and checks that it came back (it waits
  while zynthian is busy); `-r` restarts the whole kiosk session.
- It overwrites the packaged files under `/usr/share/zynthian/zynthian-ui` over SSH with sudo;
  the next package update replaces them again.

More: `tools/sync_ui.sh -h`, [qt-theme-development.md](https://github.com/hjanetzek/zynthian-ui/blob/main/docs/qt-theme-development.md).
