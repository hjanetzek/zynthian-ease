# Nura images and packages

<span class="status experimental">experimental</span>

Nura is a postmarketOS-based system for music devices. The
[nura-builds](https://github.com/hjanetzek/nura-builds) repository builds zynthian (the Qt UI,
zyncoder, zynthian-data, zynthian-webconf, the engines and LV2 plugins) as Alpine packages and
device images on GitHub Actions, and publishes them as releases.

## Images

The release [`zynthian-latest`](https://github.com/hjanetzek/nura-builds/releases/tag/zynthian-latest)
holds the newest images, replaced by each build, for example:

| Image | Device |
|---|---|
| `zynthian-google-kukui.img.zst` | Lenovo IdeaPad Duet (aarch64) |
| `zynthian-qemu-amd64.img.zst` | a QEMU VM on an x86-64 PC ([QEMU on Linux](qemu.md)) |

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

Architectures: aarch64 (built on every change), x86_64 and armv7 (weekly).

<span class="todo">TODO</span> Which packages to install for a working zynthian on a device
without the image (the kiosk session package, `zynthian-ui`, the plugin meta package
`zynthian-lv2-plugins`). *Untested.*

## Back to upstream

Nura is not an upstream zynthian system; to go back to the official zynthian, flash
[ZynthianOS](https://zynthian.org) on a Raspberry Pi.

## More

[nura-builds README](https://github.com/hjanetzek/nura-builds#readme),
[its docs](https://github.com/hjanetzek/nura-builds/tree/main/docs).
