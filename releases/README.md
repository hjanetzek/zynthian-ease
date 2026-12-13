# zynthian-ease releases

A release is a set of component commits that both builders, nura-builds (Nura/postmarketOS
packages and images) and arch-builds (Arch Linux packages), build under one name
`ease-YYYY-MM-DD[-N]`. This directory has the spec (`release.yml`) and one file per finished
release (`<release>.json`). It is outside `docs/`, so the website doesn't show it (MkDocs reads only
`docs/`; nothing in `mkdocs.yml` needs to change).

## Cutting a release

1. Edit [`release.yml`](release.yml): each component's `ref` (a branch, a tag or a full SHA).
   Branches are resolved to their head commit when the release starts.
2. **Dry run first**: Actions > release > Run workflow, `dry_run` checked (the default). Or:

   ```sh
   gh workflow run release.yml -R hjanetzek/zynthian-ease -f dry_run=true
   ```

   This uses the spec as it is on `main`, so push the spec change first if you want to try it,
   or dry-run the unchanged spec. Pushing the change cuts the real release, though (next step).
   To try a spec without releasing it, push it to a branch and run the workflow there
   (`--ref <branch>`).
3. **Release**: push the change of `release.yml` to `main`. A push that touches the spec starts a
   real release. Or by hand with `dry_run` unchecked (`-f dry_run=false`) for the spec as it is.

The release takes as long as the slowest builder, a few hours with nura-builds' three
architectures and the QEMU image. Follow it in:

- zynthian-ease's `release` run (the components, the name, the dispatches)
- the builders' `ease-release` runs (`https://github.com/hjanetzek/nura-builds/actions/workflows/ease-release.yml`,
  `.../arch-builds/actions/workflows/ease-release.yml`)
- zynthian-ease's `release-report` runs, one per builder report; the last one finishes the release

## What happens

```
release.yml (push of the spec, or by hand)
  resolve refs -> commits (git ls-remote), pick the name, key = name (dry run: name.dry-<run id>)
  branch release-state: <key>/request.json
  repository_dispatch ease-release -> nura-builds, arch-builds
       {release, key, dry_run, spec, report_to, components: {name: {repo, ref, commit}},
        builder: {name, arches, images}}

nura-builds / arch-builds ease-release.yml
  recipes moved to the commits (recipe-move.py; dry run: on a temporary branch), checked,
  built (dry run: built, not published)
  build manifest -> release ease-manifests, <key>.json
  repository_dispatch ease-built -> zynthian-ease (also on failure)
       {release, key, builder, status, manifest_url, run_url, dry_run}

release-report.yml (one run per report)
  record: release-state <key>/<builder>.json
  finish (one at a time per key): all builders reported?
    a failure  -> <key>/result.json failed; no tags, no releases file; red run
    all green  -> download + check + merge the manifests
                  dry run: list the tags it would set; result dry-run
                  release: set the tags, commit releases/<release>.json to main; result released
  daily: requests without all reports after 30 hours -> stale (red run)
```

**Waiting.** No workflow waits for hours. The request is written to the branch `release-state` and
each builder's report starts a `release-report` run. Its `record` job writes only that builder's
file (`<key>/<builder>.json`), so two reports at the same moment don't conflict: the push is
retried on top of the other one. The `finish` job runs in the concurrency group
`ease-report-<key>`, one at a time per release. If GitHub replaces a pending finish job with a
newer one, nothing is lost, because each finish job reads the whole state. Whichever finish job
sees all the reports does the finishing. A rerun of a failed builder reports again and finishes the
release once all reports are green.

**Components.** Every component in the spec is built at the resolved commit by both builders:

- zynthian-ui, zyncoder, zynthian-webconf, zynthian-packages: nura-builds builds them from
  checkouts at the commit. arch-builds moves its recipes there with a commit on its `main`
  (`track-branches.sh --ref`). In a dry run the move goes to a temporary branch instead.
- zynthian-jalv: nura-builds' recipe pins it (moved as below), while arch-builds tracks it
  (moved as above).
- uniwidgets, fm1player-lv2, edrumsynth-lv2, mdt-va-lv2, anton-ctrl: the recipes pin a commit
  or tag, and both builders **move** them to the requested commit (`recipe-move.py`, the same
  script in both; nura-builds' docs/release-manifest.md, "Recipe moves"): `_commit`, the version
  in the recipe's scheme, the checksums of the new archives, fm1player-lv2's firmware archives
  from its `firmware-sources.txt`. One commit per recipe on the builder's `main`
  (`<pkg> <version>: <repo> commit <sha> (ease-release <release>)`), in a dry run on its
  temporary branch. uniwidgets is released from tags: its ref must be a `v<version>` tag, or a
  commit that has one. A commit **older** than the recipe's fails the builder before building
  (versions only go up; see "Rollbacks and limits"), and so does a recipe the script has no
  handler for: move such a recipe by a commit in the builder first.
- Components not in the spec are built as the builders' recipes have them, and their manifests
  record them (commits, versions).

Finishing checks again that each builder's manifest names exactly the requested commit for every
component. A mismatch means no release.

**Images.** The builders build them as part of the release. nura-builds builds the images listed
under `builders.nura.images`: `x86_64: [qemu-amd64]`, the QEMU VM image (`.img.zst` and `.qcow2`,
published to nura-builds' `zynthian-latest`), and optionally `aarch64: [zynthian-rpi4]` for the
Pi kits' images. They are listed in nura-builds' manifest and in `images` here. A release that
asks for images fails without them. arch-builds builds no images in releases.

**Dry runs** build everything (both builders: the recipe moves on a temporary branch; nura-builds:
all architectures and the images, as run artifacts; arch-builds: the builds) but publish nothing, tag nothing
and commit nothing to `main`. Their manifests go to the builders' `ease-manifests` as
`<name>.dry-<run id>.json`. In the summary of the last `release-report` run you find the merged
result and the list of tags it would set (existing ones are checked, read-only). A dry run
doesn't take its name: the real release afterwards gets the same one.

## The secrets

| Secret | In | Access (fine-grained PAT, owner hjanetzek) | Used for |
|---|---|---|---|
| `EASE_DISPATCH_TOKEN` | zynthian-ease | **Contents: read and write** on `hjanetzek/nura-builds`, `hjanetzek/arch-builds` | `repository_dispatch` ease-release to the builders (GitHub requires Contents write for it) |
| `EASE_TAG_TOKEN` | zynthian-ease | **Contents: read and write** on `hjanetzek/zynthian-ui`, `zyncoder`, `zynthian-webconf`, `zynthian-packages`, `uniwidgets`, `jalv`, `mdt-lv2`, `anton-ctrl`, `fm1player-zynthian` (`TAGGED` in `tools/ease-release.py`) and `hjanetzek/nura-builds`, `hjanetzek/arch-builds` | the `ease-*` tags |
| `EASE_REPORT_TOKEN` | nura-builds and arch-builds | **Contents: read and write** on `hjanetzek/zynthian-ease` | `repository_dispatch` ease-built back to zynthian-ease |

zynthian-ease's own `GITHUB_TOKEN` writes the branch `release-state` and `releases/<release>.json`.
Commits made with it start no workflow, so the website isn't rebuilt for them.

One PAT could serve several secrets: a token with Contents read/write on the eleven
repositories covers both `EASE_DISPATCH_TOKEN` and `EASE_TAG_TOKEN`, and adding zynthian-ease
covers `EASE_REPORT_TOKEN` too. Separate tokens limit what a leaked one can do: the builders'
`EASE_REPORT_TOKEN` can then only reach zynthian-ease, not the source repositories. Keep the three
names either way. The workflows only know the names, so the tokens can be split later without
changing anything.

Without `EASE_DISPATCH_TOKEN` the release run fails at once. Without `EASE_REPORT_TOKEN` the
builders' runs end red, and the request goes stale after 30 hours. Without `EASE_TAG_TOKEN` the
finishing run fails before anything is tagged or committed. Add the token and run
`release-report` by hand with the key:
`gh workflow run release-report.yml -R hjanetzek/zynthian-ease -f key=ease-2026-12-14`.

## Reading `<release>.json` (schema 1)

```json
{
 "schema": 1,
 "release": "ease-2026-12-14", "key": "ease-2026-12-14", "dry_run": false, "status": "released",
 "date": "2026-12-14T15:02:11Z",                      // when it was finished
 "spec": {"repo": "hjanetzek/zynthian-ease", "path": "releases/release.yml", "commit": "..."},
 "run": "https://github.com/hjanetzek/zynthian-ease/actions/runs/...",           // the request
 "finished_by": "https://github.com/hjanetzek/zynthian-ease/actions/runs/...",   // the finish
 "components": {                                      // the spec, resolved
  "zynthian-ui": {"repo": "hjanetzek/zynthian-ui", "ref": "main", "commit": "67951c08..."},
  "uniwidgets": {"repo": "hjanetzek/uniwidgets", "ref": "v0.2.0", "commit": "8ef3fde5..."}
 },
 "builders": {
  "nura": {"repo": "hjanetzek/nura-builds", "commit": "...", "run": "...", "manifest_url": "...",
           "manifest": { /* nura-builds' build manifest, schema 1 */ }},
  "arch": {"repo": "hjanetzek/arch-builds", "commit": "...", "run": "...", "manifest_url": "...",
           "manifest": { /* arch-builds' build manifest */ }}
 },
 "images": [{"builder": "nura", "name": "zynthian-qemu-amd64.img.zst", "arch": "x86_64",
             "size": 1054667760, "sha256": "...", "date": "..."}],
 "tags": [
  {"repo": "hjanetzek/zynthian-ui", "commit": "67951c08...", "tag": "ease-2026-12-14",
   "components": ["zynthian-ui"], "result": "created"},
  {"repo": "hjanetzek/mdt-lv2", "commit": "1947b02d...", "tag": "ease-2026-12-14-edrumsynth-lv2",
   "components": ["edrumsynth-lv2"], "result": "created"},
  {"repo": "hjanetzek/nura-builds", "commit": "...", "tag": "ease-2026-12-14", "components": ["nura"],
   "result": "created"}
 ],
 "notes": ["nura: ...", "arch: ..."]                  // the builders' notes, prefixed
}
```

(The `//` comments are only here.) The build manifests are described in nura-builds'
[docs/release-manifest.md](https://github.com/hjanetzek/nura-builds/blob/main/docs/release-manifest.md):
per component the source repository, commit, ref and recipe, and per architecture the packages
(name, version) that the package repository had. Their `trigger` is
`{"component": "zynthian-ease", "commit": <the spec's commit>}`.

- **Tags**: lightweight, `<release>` in each repository of the tagged set at the requested commit,
  and in nura-builds and arch-builds at the commit the builder built from. A repository with
  several commits in one release (mdt-lv2: two plugins) gets `<release>-<component>` at each.
  Tags are only created, never moved. A tag of that name at another commit is a warning
  (`"result": "conflict: ..."`) and stays as it is. Components outside the tagged set are
  recorded with a note, not tagged.
- **Schema**: `schema` goes up when a field changes meaning or goes away. New fields don't
  change it.

## Rollbacks and limits

- **Rollback**: a spec that names an older tag (`zynthian-ui: ease-2026-12-13`) builds that
  commit. The package versions come from the commit's time, so the older commit gets a *lower*
  version. nura-builds would publish it, but devices won't downgrade to it. arch-builds refuses,
  because its versions only go up and a tracked recipe can't go back. A recipe-pinned component
  (uniwidgets, fm1player-lv2, ...) at an older commit than its recipe fails both builders
  (`recipe-move.py`: "... is older than the recipe's ...: versions only go up"). A real rollback
  needs a version scheme per release (nura-builds' docs/release-channels.md, "Rollback"). Until
  then, roll back by fixing forward: revert on the branch, then release.
- **Recipe moves stay**: a release whose build fails after the moves keeps the moved recipes on
  the builders' `main` (the versions only went up). A recipe-pinned component the builders'
  `recipe-move.py` doesn't know (a new kind of recipe) needs a handler there, or a recipe commit
  by hand before the release. A firmware repository added to or removed from fm1player-lv2's
  `firmware-sources.txt` needs a recipe edit by hand.
- **Between releases** the package repositories keep moving. zynthian-ui `main` pushes are no
  releases (confirmed by the user, 2026-12-13): both builders still build and publish the `main`
  packages (`zynthian-release.yml`; nura-builds also the QEMU image), without manifest or tags.
  Releases are cut only here. zynthian-ui `testing` pushes still build `zynthian-ui-testing`
  directly. Plugin sets and kernels are published as they change too. A release is its manifest, its tags and its image, not a frozen
  repository: devices that follow the repository get `main`. Release channels are the next step
  (docs/release-channels.md, (a)).
- **A failed release** gets no tags and no `releases/` file, and its name is used again by the
  next release. A builder that had already published keeps its packages published (the
  repositories are rolling anyway).
- **One request per builder at a time**: the builders' `ease-release` runs queue, and GitHub
  keeps only one pending run per group. A third request while one runs and one waits replaces the
  waiting one, which then never reports and goes stale. Don't fire releases in quick succession.
- The daily stale check marks requests that have waited 30 hours. A builder that reports later
  can still finish them: run `release-report` by hand with the key.
- Local checks: `python3 tools/test_ease_release.py` (offline; `EASE_LIVE=1` also resolves the
  spec against GitHub). `tools/ease-release.py resolve releases/release.yml` shows what a
  release would take now.
