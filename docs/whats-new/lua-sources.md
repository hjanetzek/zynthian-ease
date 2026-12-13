# Lua Sources

<span class="status experimental">experimental</span>

## What it is

**Lua Sources** is an engine for MIDI tools written as Lua scripts: sequencers and LFOs such as
Euclidean, Cartesian or Send LFO play the chain's instrument in zynthian's tempo, show their
controls as zynthian controllers, offer their outputs as [modulation](grid-layout.md) sources
and keep their state in snapshots. It can play Electra One presets (compatibility only; no
Electra One hardware is needed).

## How to use it

- It runs as a MIDI tool of a chain; for a MIDI chain of its own: Add Chain > MIDI > a
  **Lua Sources** entry.
- A processor's **Outputs** (in its options) maps its MIDI outputs to hardware ports, USB
  devices or other chains.
- <span class="todo">TODO</span> Where to get scripts / presets, and which ones come with the
  packages.

## More

[anton-engine.md](https://github.com/hjanetzek/zynthian-ui/blob/main/docs/anton-engine.md) (the engine's developer notes; "Anton" is its internal
name).
