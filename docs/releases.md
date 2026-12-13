# Releases

A **release** is a set of component commits (zynthian-ui, zyncoder, zynthian-webconf, uniwidgets,
plugins, ...) that both builders build under one name `ease-YYYY-MM-DD[-N]`:
[nura-builds](https://github.com/hjanetzek/nura-builds) (Nura / postmarketOS packages and the QEMU
image) and [arch-builds](https://github.com/hjanetzek/arch-builds) (Arch Linux packages). Each
release tags its commits with its name. How it works: [How releases work](developers/releases.md).

Between releases the package repositories keep moving: every push to zynthian-ui's `main` is
built and published too, so a device that updates its packages gets the newest `main`, which can
be newer than the release listed here. For the newest work in progress there is the testing
package (see [Nura](install/nura.md#the-newest-state-zynthian-ui-testing) and
[Arch Linux](install/arch.md#the-newest-state-zynthian-ui-testing)).

This page is generated from the release files in
[`releases/`](https://github.com/hjanetzek/zynthian-ease/tree/main/releases) at each build of
the site. Newest first.

<!-- ease:releases -->
