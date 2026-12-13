# The strand model

The fork's `main` branch is one linear series of commits on top of upstream's development
branch, ordered in **feature strands**. Each strand ends with a changelog commit and is marked
by a local branch `strand/NN-name`:

| Strand | What |
|---|---|
| 01-upstream | self-contained fixes for upstream, ordered so the most likely to be taken upstream come first |
| 03-port | the non-ZynthianOS port: paths, desktop mode, PipeWire, read-only data |
| 05-tkabs | toolkit-independent UI logic shared by the Tk and Qt UIs |
| 06-loadopt | load and start-up time; LV2 plugin state in snapshots |
| 09-devtools | the developer tools (VMs, sync, profiling, screenshots) |
| 07-qt | the Qt Quick UI |
| 08-ctrldev | controller drivers (user driver folders, HID, DrivenByMoss) |
| 10-docs | shared logs and plans |
| 11-anton | the Lua Sources engine |

Why: when the fork is rebased onto a new upstream, a strand's commits stay together, fixes that
upstream takes drop out without touching the rest, and each strand can be offered or reviewed on
its own.

More: [rebasing-onto-upstream.md, "Strands"](https://github.com/hjanetzek/zynthian-ui/blob/main/docs/rebasing-onto-upstream.md#strands) (the
rebase steps, the checks for upstream changes lost in moved code, changelogs).
