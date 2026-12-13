# Arch Linux packages

<span class="status experimental">experimental</span>

[arch-builds](https://github.com/hjanetzek/arch-builds) builds zynthian with the Qt UI, its
engines and the LV2 plugins of zynthian's factory snapshots as pacman packages for Arch Linux
(x86_64) and Arch Linux ARM (aarch64), and publishes them as a signed repository. zynthian then
runs as a normal desktop application, as your user, in a window.

<!-- ease:current-release --> The [Releases](../releases.md) page lists the Arch package versions
of each release. The repository follows zynthian-ui's `main` between releases (each push to
`main` is built and published), so `pacman -Syu` can bring a newer `zynthian-ui` than the
release's.

!!! note "Tested in containers and a VM"
    All factory snapshots load and play in CI, and the steps below were tried in a KDE Plasma
    desktop in a virtual machine; not yet on a desktop computer with real audio hardware.

## 1. Add the repository

```sh
curl -fsSLO https://raw.githubusercontent.com/hjanetzek/arch-builds/main/keys/arch-builds.asc
sudo pacman-key --add arch-builds.asc
sudo pacman-key --lsign-key 42B659DCF79126CDDCA7F28A78B1BEB69719E799
```

In `/etc/pacman.conf`, **before the `[core]` section** (a few packages carry zynthian's patches
under Arch's names):

```ini
[arch-builds]
Server = https://github.com/hjanetzek/arch-builds/releases/download/$arch
```

## 2. Install

```sh
sudo pacman -Syu pipewire-jack zynthian-desktop
sudo usermod -aG realtime,audio $USER     # then log out and in again
zynthian-factory-content                  # the factory snapshots' sound libraries, ~2.1 GB
```

If pacman asks whether to replace `jack2` with `pipewire-jack`, answer **y**.

## 3. Start

From the application menu: **zynthian** (the UI your configuration chooses, the Qt UI by
default) or **zynthian (Qt)**. In a terminal: `zynthian-desktop`.

Optional packages: `zynthian-webconf`, `drivenbymoss`, `zynthian-lv2-plugins` (all of
zynthian's default LV2 plugins, about 70 packages).

## The newest state: zynthian-ui-testing

`zynthian-ui-testing` is zynthian-ui built from its branch `testing` (work in progress, ahead of
`main` and of the releases). It replaces `zynthian-ui`:

```sh
sudo pacman -S zynthian-ui-testing    # pacman asks to remove zynthian-ui: answer y
sudo pacman -S zynthian-ui            # back to main
```

Then start zynthian again; the configuration, snapshots and presets stay. More: arch-builds'
[desktop.md](https://github.com/hjanetzek/arch-builds/blob/main/docs/desktop.md#the-testing-branch-zynthian-ui-testing).

## Back to upstream

Upstream zynthian has no Arch packages; remove these with
`sudo pacman -Rns zynthian-desktop` and the `[arch-builds]` section. Your configuration and data
stay in `~/.config/zynthian` and `~/.local/share/zynthian`.

## More

[arch-builds: zynthian on an Arch Linux desktop](https://github.com/hjanetzek/arch-builds/blob/main/docs/desktop.md)
(audio, real-time, troubleshooting).
