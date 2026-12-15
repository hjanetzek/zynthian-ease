# Nura images and packages

<span class="status experimental">experimental</span>

Nura is a postmarketOS-based system for music devices. The
[nura-builds](https://github.com/hjanetzek/nura-builds) repository builds zynthian (the Qt UI,
zyncoder, zynthian-data, zynthian-webconf, the engines and LV2 plugins) as Alpine packages and
device images on GitHub Actions, and publishes them as releases.

<!-- ease:current-release --> Its components, package versions and image checksums are on the
[Releases](../releases.md) page. The package repository and the `zynthian-latest` images follow
zynthian-ui's `main` between releases (each push to `main` is built and published), so they can
be newer than the release.

## Images

The release [`zynthian-latest`](https://github.com/hjanetzek/nura-builds/releases/tag/zynthian-latest)
holds the newest images, replaced by each build (a release's build and the builds of zynthian-ui's
`main`), for example:

| Image | Device |
|---|---|
| `zynthian-google-kukui.img.zst` | Lenovo IdeaPad Duet (aarch64) |
| `zynthian-qemu-amd64.img.zst` | a QEMU VM on an x86-64 PC ([QEMU on Linux](qemu.md#the-nura-image), `run_qemu.sh --distro nura`) |

Whether an image is the one of the current release: compare its sha256 with the one on the
[Releases](../releases.md) page (`sha256sum zynthian-qemu-amd64.img.zst`).

Write an image to a card or disk (replace `/dev/sdX`, everything on it is lost):

```sh
zstd -d < zynthian-google-kukui.img.zst | sudo dd of=/dev/sdX bs=4M
```

<span class="todo">TODO</span> How to boot the image on each device (the Duet's boot steps,
the QEMU command line), the first start, and which devices besides these get images (Raspberry
Pi 4 with a kit, ODROID N2: not published yet). *Untested as written here.*

## Packages on an existing Nura / postmarketOS device

The package repository is signed with the CI key. On the device, as root:

```sh
wget -O /etc/apk/keys/nura-builds-ci.rsa.pub https://raw.githubusercontent.com/hjanetzek/nura-builds/main/keys/nura-builds-ci.rsa.pub
echo https://github.com/hjanetzek/nura-builds/releases/download >> /etc/apk/repositories
apk update && apk upgrade
```

Architectures: aarch64, x86_64 and armv7. zynthian-ui is built for all three on every push to its
`main` and in each [release](../releases.md); the other packages when their recipes change, x86_64
and armv7 also weekly.

<span class="todo">TODO</span> Which packages to install for a working zynthian on a device
without the image (the kiosk session package, `zynthian-ui`, the plugin meta package
`zynthian-lv2-plugins`). *Untested.*

## The newest state: zynthian-ui-testing

`zynthian-ui-testing` is the Qt UI from zynthian-ui's branch `testing` (work in progress, ahead
of `main` and of the releases), built on each push to it. It provides `zynthian-ui`, so a device
has one of the two; installing it replaces `zynthian-ui`. On the device (or in the QEMU VM):

```sh
sudo apk add zynthian-ui-testing          # replaces zynthian-ui
sudo systemctl restart tinydm             # restart the zynthian session (or reboot)
```

Back to `main` (the package of the releases):

```sh
sudo apk del zynthian-ui-testing && sudo apk add zynthian-ui
sudo systemctl restart tinydm
```

The settings in `~/.config/zynthian`, snapshots and presets stay. Tried in the QEMU VM on
2026-12-13 (both ways; the Qt UI started after each switch). From a PC with a zynthian-ui checkout,
`tools/switch_ui.sh -H HOST testing` does the same over SSH, and `tools/switch_ui.sh -H HOST qt`
switches back (`-V` for a QEMU VM started with `run_qemu.sh`; `tools/switch_ui.sh -h`).

## Back to upstream

Nura is not an upstream zynthian system; to go back to the official zynthian, flash
[ZynthianOS](https://zynthian.org) on a Raspberry Pi.

## More

[nura-builds README](https://github.com/hjanetzek/nura-builds#readme),
[its docs](https://github.com/hjanetzek/nura-builds/tree/main/docs).
