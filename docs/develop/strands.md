# The strand model

The fork's `main` branch is one linear series of commits on top of upstream's development
branch, ordered in **feature strands**. Each strand ends with a changelog commit
(`changelog: <name>`, its entries in `docs/changelog/<name>.md`) and is marked by a local branch
`strand/<name>`. Strand names are plain words; the order comes from the history, not from the
names. Today, from bottom to top:

| Strand | What |
|---|---|
| upstream | self-contained fixes for upstream, ordered so fixes of recently added upstream code come first (upstream is likely to fix those first) |
| port | the non-ZynthianOS port: paths, desktop mode, PipeWire, read-only data, the first run |
| tkabs | toolkit-independent UI logic shared by the Tk and Qt UIs |
| loadopt | load and start-up time; LV2 plugin state in snapshots |
| devtools | the developer tools (VMs, sync, profiling, screenshots, CI dispatch) |
| qt | the Qt Quick UI |
| ctrldev | controller drivers (user driver folders, HID, DrivenByMoss) |
| anton | the Lua Sources engine |
| docs | shared logs and plans; always the last strand |

Why: when the fork is rebased onto a new upstream, a strand's commits stay together, fixes that
upstream takes drop out without touching the rest, and each strand can be offered or reviewed on
its own (as a stack of draft pull requests in the fork: `tools/push-strands.sh`).

## Rules

- **Each strand stands on its own.** A strand may build on the strands below it, never on the
  ones above: its top passes the tests by itself.
- **Docs stay with their feature.** Documentation of a strand's feature is part of that strand;
  the docs strand only holds shared logs and plans. Tools that belong to a feature (a fixture
  generator, an audit script) also go into that feature's strand.
- **New work** lands on the branch `dev` (the fork's `main` plus everything not sorted yet, pushed
  as `testing`). From time to time it is **placed**: each commit moves into its strand, `main`
  is rewritten and force-pushed, and `dev` restarts from it.
- **Follow-up strands** (not used yet): work of one area that needs a strand above its own (Qt
  work that needs the Lua Sources engine) goes into a follow-up strand right above that one,
  e.g. `qt-anton` above `anton`, instead of splitting commits or moving code down. Once it exists
  it is the base for new work of its area; fixes of the original strand still go there.

## Releases and rewritten history

Placements and upstream rebases rewrite `main`. A release therefore tags every component commit
it was built from (`ease-YYYY-MM-DD[-N]`), so a release's exact sources stay reachable: see
[How releases work](releases.md).

More: [rebasing-onto-upstream.md, "Strands"](https://github.com/hjanetzek/zynthian-ui/blob/main/docs/rebasing-onto-upstream.md#strands)
(the rebase steps, the checks for upstream changes lost in moved code, changelogs, the tools).
