# id:2e8ccb -- re-mint this repo's `f7d3` token (detail note)

Detail note for the TODO/ROADMAP item `<!-- id:2e8ccb -->`. Inbound as
`routed:2a77`.

## Why

Two repos minted the same 4-hex token for different items: dotclaude-skills
`f7d3` and zkm-scan `f7d3` (HEIC/HEIF input support via the optional
`pillow-heif` extra, closed and archived here). Under the ratified
dotclaude-skills rules (its
`docs/meeting-notes/2026-10-08-1515-decision-brief-backlog.md`, D27-D29) the
repo with the higher reference cost keeps the token: dotclaude-skills=33
references vs zkm-scan=16, so **zkm-scan re-mints and dotclaude-skills keeps
`f7d3`**.

## The replacement token

`id:9ed738`, minted 2026-12-05 by
`~/.claude/skills/meeting/append.sh new-ids 1 <repo>`.

It is **six** hex digits, not the four this repo's older ids use. That is not a
mistake and must not be hand-trimmed to four: the shared allocator is the only
thing that can promise fleet-wide freedom from exactly the collision this item
exists to repair, and it now mints at six. The sibling item `id:2e8ccb` is
six-wide for the same reason.

## What the rename covers

Live and archived ledgers, test identifiers, and source comments -- every place
the token acts as an **identifier**:

| File | Occurrence |
|---|---|
| `ROADMAP.md` | the `## Done (relay-verified)` line for the HEIC/HEIF item |
| `ROADMAP.archive.md` | the archived `- [x] ... [ROUTINE]` item line and its indented **Tests** / **Done-check** sub-bullets |
| `tests/test_roadmap.py` | the section banner, both `def test_f7d3_*` names, and both trailing `# roadmap:` comments |
| `src/zkm_scan/convert.py` | the `# id:` comment on the pillow-heif fallback branch |

There is no `docs/ledger-notes/f7d3.md`, so the "rename per-id note files" clause
of the inbound is a no-op here. Nothing else in the tree refers to the item:
the `features/` Gherkin and both `plugin.yaml` copies never named it, and the
`f7d3` substring that `grep` finds in `uv.lock` is a fragment of a pillow wheel
SHA-256, not a token.

## What the rename must NOT touch

- **`RELAY_LOG.md` and `CHANGELOG.md` are append-only.** Their entries are a
  record of what a past session actually did, and rewriting one would falsify
  it. The inbound says so explicitly ("never rewrite append-only logs,
  changelogs or commit messages"). The id:2e8ccb spec therefore excludes exactly
  these two files, and for that reason -- not because of where they sit.
- **Commit messages and git history.** Same reason, and rewriting them would
  need a history rewrite of a published branch.

## Why the spec reads "formerly", not a file allowlist

The RED spec for this item (`tests/test_roadmap.py`, `# roadmap:2e8ccb`) asserts
that every surviving occurrence of the old token outside those two append-only
logs sits on a line that also says **formerly** -- i.e. it is explicit
provenance, not a live reference. That is deliberate (id:856b): an exemption
keyed on a file PATH stops applying the moment `archive-closed.sh` moves the
closed item from `ROADMAP.md` into `ROADMAP.archive.md`, which turns a spec that
was green at close red at integrate on the item's own description. A
"provenance mentions say formerly" rule travels with the text across that
boundary. This note is exempt by its own id-keyed basename, which likewise does
not move.
