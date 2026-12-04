# About this fork

This is a fork of [redruin1/factorio-draftsman](https://github.com/redruin1/factorio-draftsman)
for [factorio-forge](https://github.com/Fatoom333/factorio-forge). It carries three additions
that are not going upstream (see [What is added](#what-is-added)) and two fixes that upstream
does not have yet (see [Fixed here](#fixed-here)).

Nothing is changed beyond the additions, the fixes, the weekly sync workflow, a version marker,
this file and the note at the top of the README.

## Branch

`main` — a copy of upstream `main`, updated weekly by the sync workflow. The workflow only
fast-forwards it, so nothing of the fork's own is committed there.

`main-forge` — upstream `main` at 4.0.1 (`cb56bf6`) plus the fork's commits. Version reports as
`4.0.1+forge.1`.

The previous branch, `3.3.1-forge`, was cut from the 3.3.1 tag and carried eight fixes. All of
them are now in upstream `main` in upstream's own form (below), so none is repeated here. That
branch is kept unchanged as a fallback.

To bring `main-forge` up to date: merge `main` into it, drop any change upstream now has, and
re-extract the three added pickles if upstream's default data moved to another game version. A
new upstream release conflicts with the version marker in `draftsman/_version.py` and
`test/test_version.py`; take upstream's number and keep the `+forge.N` suffix.

## Fixed here

How the data stage loads Lua files, checked against Factorio 2.1.25 with large mod sets
(`test/test_require.py`):

- a relative `require` that names no file beside the caller is looked up from the mod's root,
  and the loaded-module cache is keyed by that real path;
- the cache lives for a whole stage, across mods and across `data`, `data-updates` and
  `data-final-fixes`;
- globals made by the settings stage are gone before the data stage starts.

Mod code runs with what the game's data stage gives it (`test/test_sandbox.py`): no `io`, `os`,
`loadfile`, `dofile`, `coroutine`, `package.loadlib` or lupa's `python` module, text-only `load`,
and only `getinfo` and `traceback` in `debug`. Of Python objects Lua sees only a mod's `name` and
`location` and a file's `read` and `close`, and files are read only from the game, mods and
`compatibility` folders.

## Fixed upstream, no longer patched here

- `require` returning the cached module ([#228](https://github.com/redruin1/factorio-draftsman/issues/228)) —
  patch in `main`, issue still open;
- `space-platform-starter-pack` read without checking it exists (#229);
- `feature_flags` always `nil` (#230);
- a bounding box written both positionally and by name (#231) — `utils.read_bounding_box`;
- an entity minable into an item that was not extracted (#232) — upstream extracts
  `item-with-tags`/`-label`/`-inventory` and, deliberately, adds no fallback in `get_order`:
  `draftsman update` should fail on invalid data as the game does;
- an inserter's stated pickup and drop positions (#233) — upstream returns `None` when a
  position is unknown, rather than `(0, 0)`;
- a debug print in the constant combinator (#223);
- `encode_mod_settings` writing an unreadable `mod-settings.dat` (#235,
  [PR #236](https://github.com/redruin1/factorio-draftsman/pull/236), merged);
- the missing global `unpack` in the data stage (#237);
- `parse_energy` raising on fractional amounts (#238) — upstream returns an unrounded `float`.

## What is added

These are not bugs and are not going upstream: they are parts of the game's data draftsman
leaves out on purpose, because they are not blueprintable, and forge needs them anyway.

### Resource entities (`data.raw["resource"]`)

Ore patches, crude oil and the like. Their `category` and `minable` are the only place the game
says an item is mined rather than crafted, which `resource_category` a drill needs, and what
input fluid a patch requires. `extract_resources` writes `resources.pkl`, loaded by
`draftsman.data.resources`.

### Asteroid chunks (`data.raw["asteroid-chunk"]`)

What a Space Age asteroid collector gathers; a chunk's `minable` names the item it yields.
Without it the chunk items appear only as results of reprocessing recipes, which turn chunks into
chunks. `extract_asteroid_chunks` writes `asteroid_chunks.pkl`, loaded by
`draftsman.data.asteroid_chunks`; empty without Space Age.

### Surfaces and surface properties (`data.raw["surface"]`, `data.raw["surface-property"]`)

A planet is one kind of surface; the space platform is a `surface` with its own
`surface_properties`. The `surface-property` prototypes carry each property's `default_value`.
Both are needed to check `surface_conditions`. `extract_surfaces` writes
`[surfaces, properties]` to `surfaces.pkl`, loaded by `draftsman.data.surfaces` as `raw` and
`properties`.

### The committed default data carries the additions

`resources.pkl`, `asteroid_chunks.pkl` and `surfaces.pkl` are extracted from vanilla Factorio
2.1.17 (the `factorio-data` submodule, `draftsman update --no-mods`), the same data upstream's
own pickles come from. Upstream's pickles are left exactly as upstream generated them:
re-extracting reproduces them apart from recipe-order noise (see #214), so regenerating them
would only add a noisy diff.

## Iteration order in the data stage

The game's `pairs` walks a table in the order its keys were added, and mods build prototypes
on that: where several recipes make an item, the one seen decides what it recycles into. Stock
Lua's order differs from run to run, so the same mod set produced different recipes each time.
`compatibility/interface.lua` gives `data.raw` and its per-type tables the order of insertion
and every other table a sorted one; `convert_table_to_dict` sorts too. With the mod sets
tried, recipe names, ingredients and results match `factorio --dump-data` (2.1.25). A table
other than the prototype tables is still not walked in the game's order: lists a mod builds
that way, such as the effects of a technology, can come out in a different sequence.

## Circuit settings of Factorio 2.1

Read from blueprints made by Factorio 2.1.25 itself:

- `input_networks` / `output_networks` on boilers and labs, `input_networks` on land mines
  (they have no output). Radars do not let the wires be chosen.
- `set_requests` / `read_contents` on the cargo landing pad, `read_fuel` on labs.
- The signals of a selector combinator's time mode default to none: the game outputs nothing
  for a signal the blueprint leaves out.
- `SpacePlatformHub.request_missing_construction_materials` defaults to `False`, which is what
  the game takes a blueprint without it to mean.

## Verified

The three added pickles hold the same data when re-extracted from the vanilla Factorio 2.1.20
data of upstream 4.0.1 as the committed ones (from 2.1.17): 12 resources, 15 asteroid chunks,
the space platform surface and 6 surface properties.
