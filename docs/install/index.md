# Install & try

<!-- ease:current-release --> The Nura images and packages, the QEMU image and the Arch Linux
packages are built from the same commits for each release; see [Releases](../releases.md) for
what is in it. Between releases they follow zynthian-ui's `main`, and `zynthian-ui-testing` has
the newest work in progress ([Nura](nura.md#the-newest-state-zynthian-ui-testing),
[Arch Linux](arch.md#the-newest-state-zynthian-ui-testing)).

Five ways to run the fork, from the least to the most effort:

| Way | For | Effort |
|---|---|---|
| [Try it on ZynthianOS](zynthianos.md) | a Raspberry Pi already running zynthian's official image | one script; keep an SD card copy |
| [QEMU on Linux](qemu.md) | any x86-64 Linux PC (Debian/Ubuntu, Arch): a VM in a window | a few packages and one script |
| [Arch Linux packages](arch.md) | an Arch Linux (or Arch Linux ARM) desktop | add a repository, install |
| [Nura images and packages](nura.md) | Nura / postmarketOS devices (a tablet, a Pi 4 kit) and a QEMU VM | write an image |
| [Desktop from a checkout](desktop-checkout.md) | trying changes, development | a git checkout and packages, or a source build |

!!! warning "Unofficial and work in progress"
    None of this is supported by the zynthian team. Keep backups of snapshots that matter.
    Steps marked *untested* have not been tried end to end on real hardware.
