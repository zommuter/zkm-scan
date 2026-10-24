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

- [x] [ROUTINE] Namespace the frontmatter key `ocr_chars` -> `scan_ocr_chars` (frontmatter emission ONLY; the identically-named skip-log field stays). Owner decided the rename 2026-07-11 (REVIEW_ME id:1686), per the id:874c flat-namespacing precedent; existing scan stores already carry the bare key and the migration is accepted. <!-- id:1686 -->
  - **Why**: zkm core id:e2c4 added a warn-level conformance rule (`zkm.conformance.validate_frontmatter`) — a plugin-emitted bare scalar frontmatter key must be core-owned or `<plugin>_`-prefixed. id:874c namespaced the sibling `ocr_confidence` → `scan_ocr_confidence` per the owner's 2026-06-13 flat-namespacing ruling, but left the `ocr_chars` frontmatter key bare. Core now flags it, which fails the aae8 conformance assertion. Regression surfaced 2026-07-04 (empty zkm-scan window; drift entered via the `zkm==0.16.0` editable dep, not a zkm-scan commit).
  - **Scope precision**: rename ONLY the FRONTMATTER emission in the `fm` dict literal in `_emit_md` (`"ocr_chars": len(text)`). The identically-named `ocr_chars` in the `below-min-chars` skip-log entry a few lines above is a `.zkm-state/zkm-scan-skipped.jsonl` JSON field, NOT md frontmatter — the conformance rule does not reach it; leave it, and leave its consumer in `tests/test_roadmap.py` (`entries[0]["ocr_chars"] == 1`), UNCHANGED. A blanket find-and-replace over the file is the failure mode this item is most likely to hit; the RED spec asserts both halves.
  - **Acceptance**: emitted md frontmatter carries `scan_ocr_chars:` and no bare `ocr_chars:`, with identical value semantics (`len(text)`). Update the frontmatter-key consumers in the same commit: `tests/test_convert.py` (`post.metadata["scan_ocr_chars"] > 0`), `ARCHITECTURE.md` §Output model, and `CLAUDE.md` §Behavioral contract. Decision-driven rename per the same owner ruling as id:874c — NOT a weakening.
  - **Tests**: the `# roadmap:1686` block in `tests/test_roadmap.py` is the RED spec, authored by handoff 2026-10-23: `test_1686_frontmatter_key_is_namespaced`, `test_1686_namespaced_key_tracks_the_real_length`, `test_1686_pdf_path_is_namespaced_too` and `test_1686_no_conformance_finding_mentions_ocr_chars` are RED today, and `test_1686_skip_log_field_is_NOT_renamed` is a labelled green regression-guard that must STAY green (it pins that the skip-ledger field is not renamed). `test_aae8_exif_date_is_tz_aware_and_conformant` also goes from red to green with this rename.
  - **Done-check**: the full-suite command in the header above, fully green (0 failed). Mapped single test: `... -m pytest -q tests/test_roadmap.py -k 1686`.
  - **Context**: `_emit_md` in `src/zkm_scan/convert.py`; mirrors the closed id:874c (`ocr_confidence`); the core rule is the `CORE_OWNED_SCALARS` / `<plugin>_` branch at the end of `validate_frontmatter` in `zkm/src/zkm/conformance.py` (id:e2c4), and ARCHITECTURE.md §Frontmatter key registry posture records which branch applies to which key.
  - **The 2026-07-11 decision-gate is DISCHARGED (handoff C2, 2026-10-23)**. The gate note read: *"Done-check needs `original` core-registered in zkm core (id:df3e, folded into f421, not yet landed in another repo) — needs reviewer decision on how to re-scope id:1686's Done-check or wait for f421."* Measured here: `validate_frontmatter` returns exactly TWO findings on a JPEG-sourced md, `ocr_chars` and `original`. Only the first is this repo's to fix; `original` is a cross-plugin key awaiting core registration in zkm-calendar's `[INPUT - meeting]` id:f421 and no zkm-scan commit can clear it. The old done-check (`findings == []`) was therefore unsatisfiable in-repo — a scoping defect, not a design question, so re-scoping it is a reviewer re-scope and NOT a re-decision of the rename the owner already made. `test_aae8_...` now asserts the `original` warn is the ONLY residue, which fails in BOTH directions: red if zkm-scan regresses, and red once core registers `original` (at which point tighten it back to `== []`). The item needs no meeting and is executor-ready.
  - **The 2026-10-23 handback gate is DISCHARGED and the lane restored to `[ROUTINE]` (review 2026-10-24)**. The handback was correct about the facts and wrong about the route: `test_1686_namespaced_key_tracks_the_real_length` really was unsatisfiable, but because its own FIXTURE ended in a space while `_ocr_image` returns `image_to_string(...).strip()` -- 739 vs 740. That is a spec-authoring defect the reviewer fixes (review.md 5, re-scope), not an owner decision, so `route:decision-gate` was the wrong classification and no /meeting is needed. The fixture is now `" ".join(["Line of OCR output."] * 37)` (739 chars, no trailing whitespace); the assertion logic is UNCHANGED. Positive control run by the reviewer: with the single `_emit_md` key rename applied and nothing else, all five `roadmap:1686` tests AND `test_aae8_...` go green and the only residual failure is `tests/test_convert.py::test_convert_creates_md_with_correct_frontmatter`, the consumer this item's Acceptance already names. The rename was then reverted; the item is open, executor-ready and one session's work.

## Done (relay-verified)

- id:6913 — zkm-pdf routing contract (text-layer probe + pdf-producer sidecar skip)
- id:8810 — below-threshold skip ledger (no re-OCR on unchanged threshold)
- id:c199 — configurable DPI for PDF rasterization (default 300)
- id:5d7d — OCR confidence in frontmatter (observe-only)
- id:f7d3 — HEIC/HEIF support via optional pillow-heif extra
- id:aae8 — tz-aware EXIF dates + pages field for PDF-sourced docs
- id:5c02 — graceful ValueError for missing tesseract language packs
- id:874c — namespace OCR confidence key `ocr_confidence` → `scan_ocr_confidence`
- id:600c — DST-safe EXIF timezone offset (IANA zone on the photo's own date)
- id:02bd — adopt shared `zkm.pdftext` helper for scanned-only routing (stripped char count + `resolve_threshold`; verified green 2026-06-26)
