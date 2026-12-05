# Roadmap <!-- relay roadmap v1 -->

Executor-facing task spec. Each item is sized for ONE Sonnet session. Items are
the single source of truth — TODO.md carries only a summary line. Executors tick
checkboxes; only the reviewer adds, removes, or re-scopes items.

All implementation goes into `src/zkm_scan/convert.py` (NEVER the root shim).

`uv run pytest` CANNOT work in a relay worktree (the editable `zkm` dep is a
relative path). Every done-check below therefore uses the venv form documented in
CLAUDE.md §`uv run` does NOT work in a relay worktree:

```sh
PYTHONPATH="$PWD/src:$PWD/tests" \
  ~/src/zkm/plugins/zkm-scan/.venv/bin/python -m pytest -q -p no:cacheprovider
```

## Items

- [ ] [ROUTINE] **Re-mint the colliding item token (formerly `f7d3`) as `id:9ed738`** <!-- id:2e8ccb -->
  - **Why**: dotclaude-skills minted the same 4-hex token for a different item and
    keeps it (33 references there vs 16 here), per its ratified D27-D29. Background,
    the full occurrence inventory and the append-only carve-out:
    `docs/ledger-notes/2e8ccb.md`. The replacement token `9ed738` is already minted
    by the shared allocator -- do NOT mint another one, and do NOT trim it to four
    hex digits.
  - **Acceptance**, clause by clause:
    1. `ROADMAP.md`'s `## Done (relay-verified)` line for the HEIC/HEIF item names
       `id:9ed738`.
    2. `ROADMAP.archive.md`'s archived HEIC/HEIF item names `id:9ed738` on its
       `- [x]` line, and so do its indented **Tests** and **Done-check** sub-bullets
       (the done-check's `-k` selector included).
    3. `tests/test_roadmap.py` names `9ed738` in the HEIC/HEIF section banner, in both
       test function names (`test_9ed738_heic_without_pillow_heif_logs_notice`,
       `test_9ed738_heic_processed_when_supported`), and in both trailing
       `# roadmap:` comments.
    4. `src/zkm_scan/convert.py`'s `# id:` comment on the pillow-heif fallback branch
       names `9ed738`.
    5. Every occurrence of the old token that still exists anywhere in the tracked
       `*.md` / `*.py` / `*.yaml` / `*.yml` / `*.feature` set is **provenance**: its
       line also contains the word `formerly`. Exempt: the append-only `RELAY_LOG.md`
       and `CHANGELOG.md` (rewriting a past session's record would falsify it -- the
       inbound forbids it), and the detail note `docs/ledger-notes/2e8ccb.md`, exempt
       by its id-keyed basename rather than by path (id:856b: a path-keyed exemption
       stops applying when `archive-closed.sh` moves the closed item into
       `ROADMAP.archive.md`).
    6. The suite stays green: the two renamed tests still run (one of them
       `importorskip`-guarded on the optional `heic` extra, a by-design skip), and no
       test id containing the old token is collected any more.
  - **Tests**: `tests/test_roadmap.py::test_2e8ccb_old_token_remints_to_new_token`,
    `::test_2e8ccb_surviving_old_token_mentions_are_provenance`,
    `::test_2e8ccb_renamed_heic_tests_are_collected` (all three `# roadmap:2e8ccb`;
    RED as authored -- verified red 2026-12-05). The spec builds the old token from
    fragments at runtime so the spec file itself never carries the literal and needs
    no exemption of its own.
  - **Done-check**:
    ```sh
    PYTHONPATH="$PWD/src:$PWD/tests" \
      ~/src/zkm/plugins/zkm-scan/.venv/bin/python -m pytest -q -p no:cacheprovider \
      -k "2e8ccb or 9ed738"
    ```
    then the full suite with no `-k`.
  - **Do NOT**: touch `RELAY_LOG.md`, `CHANGELOG.md`, or git history; delete the
    archived item or the source comment to satisfy clause 5 (clauses 1-4 name each
    place the new token must appear, so deletion fails them).

## Done (relay-verified)

- id:6913 — zkm-pdf routing contract (text-layer probe + pdf-producer sidecar skip)
- id:8810 — below-threshold skip ledger (no re-OCR on unchanged threshold)
- id:c199 — configurable DPI for PDF rasterization (default 300)
- id:5d7d — OCR confidence in frontmatter (observe-only)
- id:9ed738 — HEIC/HEIF support via optional pillow-heif extra
- id:aae8 — tz-aware EXIF dates + pages field for PDF-sourced docs
- id:5c02 — graceful ValueError for missing tesseract language packs
- id:874c — namespace OCR confidence key `ocr_confidence` → `scan_ocr_confidence`
- id:600c — DST-safe EXIF timezone offset (IANA zone on the photo's own date)
- id:02bd — adopt shared `zkm.pdftext` helper for scanned-only routing (stripped char count + `resolve_threshold`; verified green 2026-06-26)
