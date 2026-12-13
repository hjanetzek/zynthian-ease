# How releases work

A **release** is a set of component commits that the two builders,
[nura-builds](https://github.com/hjanetzek/nura-builds) (Nura / postmarketOS packages for aarch64,
armv7 and x86_64, and the QEMU image) and [arch-builds](https://github.com/hjanetzek/arch-builds)
(Arch Linux packages for x86_64 and aarch64), build under one name. The finished releases are on
the [Releases](../releases.md) page.

## Cutting one

Releases are cut from this site's repository,
[hjanetzek/zynthian-ease](https://github.com/hjanetzek/zynthian-ease):

1. [`releases/release.yml`](https://github.com/hjanetzek/zynthian-ease/blob/main/releases/release.yml),
   the spec, names each component's repository and ref (a branch, a tag or a commit).
2. Its workflow `release` resolves the refs to commits once and asks both builders to build
   exactly these commits. A dry run builds everything and publishes nothing.
3. Each builder builds, publishes and reports back with a **build manifest** (per component the
   source repository, commit and packages; the images). When both have reported green, the
   workflow `release-report` merges them into `releases/<release>.json`, sets the tags and commits
   the file, and the next build of this site shows it.

The steps, the secrets and the file format:
[releases/README.md](https://github.com/hjanetzek/zynthian-ease/blob/main/releases/README.md).
The build manifests: nura-builds'
[docs/release-manifest.md](https://github.com/hjanetzek/nura-builds/blob/main/docs/release-manifest.md).

The branch `release-state` of zynthian-ease holds the workflows' state (requests and the builders'
reports). It is machine state, not part of the site: it is never merged.

## Names and tags

The name is `ease-YYYY-MM-DD` (the UTC date), with `-2`, `-3`, ... when that day already has
one. A release sets **lightweight tags** of its name at the released commits in the tagged
repositories: zynthian-ui, zyncoder, zynthian-webconf, zynthian-packages, uniwidgets, jalv,
mdt-lv2, anton-ctrl, fm1player-zynthian, and in nura-builds and arch-builds at the commit each
builder built from. A repository with several components in one release gets
`<release>-<component>` (mdt-lv2: `ease-2026-12-13-2-edrumsynth-lv2`, `...-mdt-va-lv2`). Tags are
only created, never moved. A failed release sets no tags, and the next release takes its name.

So `git checkout ease-2026-12-13-2` in zynthian-ui gives the UI of that release, and its
changelog is in `docs/changelog/` at that tag.

## Pushes to `main` are not releases

Every push to zynthian-ui's `main` (after its tests) still has both builders build and publish
the `zynthian-ui` package, and nura-builds also builds the QEMU image (release `zynthian-latest`).
That run writes **no manifest and sets no tags**: devices that follow the package repositories get
`main`, between releases too. A release is its manifest, its tags and its image, not a frozen
package repository (release channels are a next step: nura-builds'
[docs/release-channels.md](https://github.com/hjanetzek/nura-builds/blob/main/docs/release-channels.md)).

## The testing channel

zynthian-ui's branch `testing` (work in progress, ahead of `main`) is built on each push as the
package **`zynthian-ui-testing`**, by both builders. It provides `zynthian-ui`, so a device has
one of the two installed:

- Nura / the QEMU image: `sudo apk add zynthian-ui-testing`, back with
  `sudo apk del zynthian-ui-testing && sudo apk add zynthian-ui`
  ([details](../install/nura.md#the-newest-state-zynthian-ui-testing)); from a PC with a checkout:
  zynthian-ui's `tools/switch_ui.sh testing` and `tools/switch_ui.sh qt`.
- Arch Linux: `sudo pacman -S zynthian-ui-testing`, back with `sudo pacman -S zynthian-ui`
  ([details](../install/arch.md#the-newest-state-zynthian-ui-testing)).

Releases never contain `zynthian-ui-testing`.
