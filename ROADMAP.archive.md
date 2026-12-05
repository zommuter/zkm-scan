# ROADMAP archive
- [x] Honor the zkm-pdf routing contract: skip text-layer PDFs [ROUTINE] <!-- id:6913 -->
  - **Acceptance**: A PDF whose CAS sidecar already lists a `pdf` producer is not
    OCR'd and produces no md. A PDF with an extractable text layer of ≥
    `pdf_text_threshold` chars (new config key, default 100 — mirrors zkm-pdf's
    `min_text_chars`) is not OCR'd; instead one line is appended to
    `<store>/.zkm-state/zkm-scan-skipped.jsonl` with `reason: "text-layer"` and
    the probed char count (`text_chars`). Scanned-only PDFs (no/short text
    layer) keep being OCR'd exactly as before. Probe uses `pypdf` (add to
    dependencies; also add the `pdf_text_threshold` entry to BOTH plugin.yaml
    copies). Probe failures (corrupt PDF) fall through to OCR — when in doubt,
    scan.
  - **Tests**: `tests/test_roadmap.py::test_6913_pdf_producer_sidecar_skipped`,
    `::test_6913_text_layer_pdf_skipped_and_logged` (`# roadmap:6913`)
    (currently RED); `::test_6913_scanned_pdf_still_processed` is a
    green-by-design guard — it must STAY green (do not over-skip)
  - **Done-check**: `uv run pytest tests/test_roadmap.py -k 6913`
  - **Context**: ARCHITECTURE.md §Routing contract (chosen policy + rejected
    alternatives; judgment call in REVIEW_ME.md). zkm-pdf reference:
    `~/src/zkm/plugins/zkm-pdf/src/zkm_pdf/convert.py` (`_extract_text`,
    `_log_skipped`). Applies to both input paths (inbox + source_dir).
- [x] Skip-ledger for below-threshold OCR output (stop re-OCR every run) [ROUTINE] <!-- id:8810 -->
  - **Acceptance**: When OCR output falls below `min_text_chars`, the file's
    sha256 is recorded in `.zkm-state/zkm-scan-skipped.jsonl` with
    `reason: "below-min-chars"`, the observed `ocr_chars`, and the `threshold`
    in effect. Subsequent runs consult the ledger and do NOT re-OCR a sha whose
    recorded `threshold` equals the current `min_text_chars`; if the configured
    threshold changed, the file is re-OCR'd (entry superseded by appending a new
    line — the ledger is append-only, last entry per sha wins). Ledger read
    failures (missing/corrupt lines) degrade to re-OCR, never crash.
  - **Tests**: `tests/test_roadmap.py::test_8810_below_threshold_not_reocred`,
    `::test_8810_skip_logged_with_reason` (`# roadmap:8810`) (currently RED)
  - **Done-check**: `uv run pytest tests/test_roadmap.py -k 8810`
  - **Context**: ARCHITECTURE.md §Dedup & idempotency. Shares the ledger
    format/helper with 6913 (see header note).
- [x] Graceful error for missing tesseract language packs [ROUTINE] <!-- id:5c02 -->
  - **Acceptance**: Before any OCR work, the configured `lang` string is split
    on `+` and checked against `pytesseract.get_languages()`; if any requested
    pack is missing, `convert()` raises `ValueError` whose message names the
    missing pack(s), the full configured `lang`, and a generic install hint
    ("install the tesseract language data for ..." — no distro-specific
    command; published-generic rule). If `get_languages()` itself raises
    (tesseract absent/old), the pre-check is skipped silently and behavior is
    unchanged — the pre-check must never introduce a new failure mode for
    environments that worked before.
  - **Tests**: `tests/test_roadmap.py::test_5c02_missing_language_pack_clear_error`,
    `::test_5c02_get_languages_unavailable_falls_through` (`# roadmap:5c02`)
    (first RED; second is a green-by-design guard for the fall-through clause)
  - **Done-check**: `uv run pytest tests/test_roadmap.py -k 5c02`
  - **Context**: mock seam `zkm_scan.convert.pytesseract.get_languages`.
- [x] Configurable DPI for PDF rasterization [ROUTINE] <!-- id:c199 -->
  - **Acceptance**: New config key `dpi` (int, default 300) forwarded as
    `dpi=` kwarg to `pdf2image.convert_from_path` for every PDF. Default 300
    (OCR-quality choice over pdf2image's implicit 200 — judgment call in
    REVIEW_ME.md). Entry added to BOTH plugin.yaml copies. Images are
    unaffected.
  - **Tests**: `tests/test_roadmap.py::test_c199_default_dpi_300`,
    `::test_c199_configured_dpi_forwarded` (`# roadmap:c199`) (currently RED)
  - **Done-check**: `uv run pytest tests/test_roadmap.py -k c199`
  - **Context**: `_ocr_pdf` / `_pdf_to_pil_images` in `src/zkm_scan/convert.py`.
- [x] Record OCR confidence in frontmatter (observe-only) [ROUTINE] <!-- id:5d7d -->
  - **Acceptance**: Each emitted md gains `ocr_confidence`: the mean of all
    word-level confidences ≥ 0 from `pytesseract.image_to_data` (dict output),
    across all pages for PDFs, rounded to 1 decimal. No skipping/flagging based
    on the value — observe before preventing (per global design heuristics);
    junk detection policy comes later with real data. If `image_to_data` is
    unavailable or returns no words, omit the key rather than writing null.
  - **Tests**: `tests/test_roadmap.py::test_5d7d_ocr_confidence_in_frontmatter`
    (`# roadmap:5d7d`) (currently RED)
  - **Done-check**: `uv run pytest tests/test_roadmap.py -k 5d7d`
  - **Context**: REVIEW_ME.md (definition of the mean). Watch cost: do not run
    tesseract twice per image — either derive text from `image_to_data` output
    or accept one extra pass and say so in the commit message.
- [x] HEIC/HEIF input support via optional pillow-heif [ROUTINE] <!-- id:9ed738 -->
  - **Acceptance**: `.heic`/`.heif` join the scannable extensions. Support is
    probed by a LAZY `import pillow_heif` at convert() time (not module import —
    the dep is optional and must not break plain installs):
    available → `pillow_heif.register_heif_opener()` once, files OCR'd like any
    image; unavailable → each `.heic`/`.heif` candidate is logged to
    `.zkm-state/zkm-scan-skipped.jsonl` with `reason: "heic-unsupported"`
    instead of being silently invisible. `pillow-heif` goes into a new
    `[project.optional-dependencies] heic` extra, NOT core dependencies.
  - **Tests**: `tests/test_roadmap.py::test_9ed738_heic_without_pillow_heif_logs_notice`
    (RED), `::test_9ed738_heic_processed_when_supported` (importorskip-guarded)
    (`# roadmap:9ed738`)
  - **Done-check**: `uv run pytest tests/test_roadmap.py -k 9ed738`
  - **Context**: extension sets `_IMAGE_EXTS`/`_SCAN_EXTS`; ledger helper from
    6913/8810.
  - **Provenance**: this item was formerly keyed `f7d3`, re-minted to `id:9ed738`
    on 2026-12-05 by id:2e8ccb after a cross-repo collision with a different
    dotclaude-skills item (ratified dotclaude-skills
    `docs/meeting-notes/2026-10-08-1515-decision-brief-backlog.md` D27-D29:
    costlier side keeps, re-mints use the 6-hex width, the re-minted item records
    its old token). Detail: `docs/ledger-notes/2e8ccb.md`.
- [x] Frontmatter conformance: tz-aware EXIF dates + pages for PDFs [ROUTINE] <!-- id:aae8 -->
  - **Acceptance**: (1) The EXIF date path produces a tz-aware ISO 8601 string —
    EXIF `DateTimeOriginal` has no timezone, so attach the LOCAL timezone
    (`datetime.astimezone()` on the naive value), matching the mtime path's
    behavior. Emitted docs pass `zkm.conformance.validate_frontmatter` with
    zero findings. (2) PDF-sourced mds gain `pages: <int>` (total page count,
    including blank ones), matching zkm-pdf's field for cross-plugin frontmatter
    parity.
  - **Tests**: `tests/test_roadmap.py::test_aae8_exif_date_is_tz_aware_and_conformant`,
    `::test_aae8_pdf_frontmatter_has_pages` (`# roadmap:aae8`) (currently RED)
  - **Done-check**: `uv run pytest tests/test_roadmap.py -k aae8`
  - **Context**: `_exif_datetime`/`_exif_str_to_iso` in convert.py; core schema
    in `src/zkm/conformance.py` (zkm core, importable from this env).
  - **Note (2026-07-04 review)**: the feature (tz-aware EXIF + pages) is intact, but
    `test_aae8_exif_date_is_tz_aware_and_conformant` is currently RED — collateral of the
    bare `ocr_chars` frontmatter key core now warns on. Fix owned by open id:1686; this
    item stays closed on its own acceptance.
- [x] Namespace the OCR confidence frontmatter key `ocr_confidence` → `scan_ocr_confidence` [ROUTINE] <!-- id:874c -->
  - **Why**: Owner decision 2026-06-13 (REVIEW_ME 5d7d / zkm id:cfd1, frontmatter-schema
    mtg): the field is plugin-private (single OCR producer) and must follow the flat
    `<plugin>_<key>` namespacing rule. Item 5d7d shipped the bare `ocr_confidence` key
    (convert.py ~line 287) — this refines it to the agreed name.
  - **Acceptance**: Emitted md frontmatter uses `scan_ocr_confidence:` (not
    `ocr_confidence:`); same observe-only value semantics as 5d7d (mean word-level
    confidence ≥0, rounded to 1 decimal, omit when unavailable). Update the 5d7d test's
    assertion to the new key name (decision-driven rename, NOT a weakening — the original
    `ocr_confidence` assertion is superseded by owner ruling). Reverts to bare
    `ocr_confidence` ONLY if a second OCR consumer is named at implementation time.
  - **Done-check**: `uv run pytest tests/test_roadmap.py -k 5d7d`
  - **Context**: convert.py ~line 287 (`fm["ocr_confidence"] = confidence`). Supersedes
    the closed 5d7d acceptance on the key name only.
- [x] DST-safe EXIF timezone offset (IANA zone, photo's own date) [ROUTINE] <!-- id:600c -->
  - **Why**: Owner decision 2026-06-13 (REVIEW_ME aae8): item aae8 shipped
    `dt.astimezone()` (convert.py `_exif_str_to_iso`, line 491) which attaches the
    machine's CURRENT UTC offset, mixing up DST — a summer photo processed in winter
    gets the winter offset. Safeguard: resolve the offset from a named IANA zone applied
    to the photo's OWN naive date.
  - **Acceptance**: `_exif_str_to_iso` localizes the naive EXIF datetime via
    `zoneinfo.ZoneInfo(<local IANA zone>)` so the offset reflects the photo's date, not
    "now". A naive Jan EXIF date and a naive Jul EXIF date on a DST zone (Europe/Zurich)
    must yield `+01:00` and `+02:00` respectively. Still passes
    `zkm.conformance.validate_frontmatter`. Add a test asserting the Jan/Jul offsets.
  - **Done-check**: `uv run pytest tests/test_roadmap.py -k aae8`
  - **Context**: convert.py `_exif_str_to_iso` (~line 483-493). Same safeguard applies to
    zkm-photo 33e5 (cross-repo — routed to shared inbox). Supersedes the
    `datetime.astimezone()` instruction in the closed aae8 acceptance.
- [x] Switch zkm-scan to the shared `zkm.pdftext` helper (unify scanned-only routing with zkm-pdf) [ROUTINE] <!-- id:02bd -->
  - **DECIDED** 2026-06-18 (D2, `dotclaude-skills/docs/meeting-notes/2026-06-18-1219-cross-gated-hard-triage.md`) + helper BUILT 2026-06-22 (`zkm/src/zkm/pdftext.py`). No longer a meeting — only the adoption never landed: zkm-scan still uses its OWN local `pdf_text_threshold` (`src/zkm_scan/convert.py:106`, `int(config.get("pdf_text_threshold", 100))`), not the shared helper, so cross-plugin drift (a PDF processed by neither) is still possible.
  - **Acceptance**: zkm-scan resolves the threshold via `zkm.pdftext.resolve_threshold` (the single shared `pdf_text_threshold` key) instead of its local `config.get` (`src/zkm_scan/convert.py:106`, currently `int(config.get("pdf_text_threshold", 100))`); the `min_text_chars=10` OCR floor stays SEPARATE (it's a different concern). Deprecate the local key path as a one-release alias. Coordinated with id:9475 (zkm-pdf side). RED test: zkm-pdf and zkm-scan return the SAME scanned-only verdict for the same PDF + threshold.
  - **Done-check**: `uv run pytest tests/test_roadmap.py -k 02bd`
  - **History**: Originally `[HARD — meeting]`/GATED-for-`/meeting` id:2d20 (the cross-repo
    `zkm.pdftext` helper + shared-key API design). The DESIGN is settled and the HELPER shipped
    2026-06-22 (`zkm/src/zkm/pdftext.py`, providing `resolve_threshold`/`probe`/`is_scanned_only`,
    adopting zkm-pdf's `.strip()`+skip-empty-pages semantics, id:1055-reviewed) — so this is no
    longer a meeting and no longer HARD: only the single-repo ADOPTION (swapping zkm-scan's local
    `config.get` for the shared resolver) remains, which is one Sonnet session. Subsumes zkm-pdf
    id:9475. See `dotclaude-skills/docs/meeting-notes/2026-06-18-1219-cross-gated-hard-triage.md`.

- [x] [INPUT — meeting] The `original` frontmatter key cross-plugin registry ruling — RESOLVED 2026-07-14 (no meeting needed; decided by the cfd1/f421 D2/D3 field doctrine): `original` is a cross-plugin scalar with UNIFORM meaning (store-relative path to the preserved original source; 4 emitters zkm-pdf/eml/photo/scan) → REGISTER CORE-OWNED (like sha256/subject/project), NOT namespaced. Work FOLDED into the f421 cross-plugin sweep (zkm-calendar). Split from id:1686 (2026-07-14). <!-- id:df3e -->

- [x] [ROUTINE] Namespace the frontmatter key `ocr_chars` -> `scan_ocr_chars` (frontmatter emission ONLY; the identically-named skip-log field stays). Owner decided the rename 2026-07-11 (REVIEW_ME id:1686), per the id:874c flat-namespacing precedent; existing scan stores already carry the bare key and the migration is accepted. <!-- id:1686 -->
  - **Why**: zkm core id:e2c4 added a warn-level conformance rule (`zkm.conformance.validate_frontmatter`) — a plugin-emitted bare scalar frontmatter key must be core-owned or `<plugin>_`-prefixed. id:874c namespaced the sibling `ocr_confidence` → `scan_ocr_confidence` per the owner's 2026-06-13 flat-namespacing ruling, but left the `ocr_chars` frontmatter key bare. Core now flags it, which fails the aae8 conformance assertion. Regression surfaced 2026-07-04 (empty zkm-scan window; drift entered via the `zkm==0.16.0` editable dep, not a zkm-scan commit).
  - **Scope precision**: rename ONLY the FRONTMATTER emission in the `fm` dict literal in `_emit_md` (`"ocr_chars": len(text)`). The identically-named `ocr_chars` in the `below-min-chars` skip-log entry a few lines above is a `.zkm-state/zkm-scan-skipped.jsonl` JSON field, NOT md frontmatter — the conformance rule does not reach it; leave it, and leave its consumer in `tests/test_roadmap.py` (`entries[0]["ocr_chars"] == 1`), UNCHANGED. A blanket find-and-replace over the file is the failure mode this item is most likely to hit; the RED spec asserts both halves.
  - **Acceptance**: emitted md frontmatter carries `scan_ocr_chars:` and no bare `ocr_chars:`, with identical value semantics (`len(text)`). Update the frontmatter-key consumers in the same commit: `tests/test_convert.py` (`post.metadata["scan_ocr_chars"] > 0`), `ARCHITECTURE.md` §Output model, and `CLAUDE.md` §Behavioral contract. Decision-driven rename per the same owner ruling as id:874c — NOT a weakening.
  - **Tests**: the `# roadmap:1686` block in `tests/test_roadmap.py` is the RED spec, authored by handoff 2026-10-23: `test_1686_frontmatter_key_is_namespaced`, `test_1686_namespaced_key_tracks_the_real_length`, `test_1686_pdf_path_is_namespaced_too` and `test_1686_no_conformance_finding_mentions_ocr_chars` are RED today, and `test_1686_skip_log_field_is_NOT_renamed` is a labelled green regression-guard that must STAY green (it pins that the skip-ledger field is not renamed). `test_aae8_exif_date_is_tz_aware_and_conformant` also goes from red to green with this rename.
  - **Done-check**: the full-suite command in the header above, fully green (0 failed). Mapped single test: `... -m pytest -q tests/test_roadmap.py -k 1686`.
  - **Context**: `_emit_md` in `src/zkm_scan/convert.py`; mirrors the closed id:874c (`ocr_confidence`); the core rule is the `CORE_OWNED_SCALARS` / `<plugin>_` branch at the end of `validate_frontmatter` in `zkm/src/zkm/conformance.py` (id:e2c4), and ARCHITECTURE.md §Frontmatter key registry posture records which branch applies to which key.
  - **The 2026-07-11 decision-gate is DISCHARGED (handoff C2, 2026-10-23)**. The gate note read: *"Done-check needs `original` core-registered in zkm core (id:df3e, folded into f421, not yet landed in another repo) — needs reviewer decision on how to re-scope id:1686's Done-check or wait for f421."* Measured here: `validate_frontmatter` returns exactly TWO findings on a JPEG-sourced md, `ocr_chars` and `original`. Only the first is this repo's to fix; `original` is a cross-plugin key awaiting core registration in zkm-calendar's `[INPUT - meeting]` id:f421 and no zkm-scan commit can clear it. The old done-check (`findings == []`) was therefore unsatisfiable in-repo — a scoping defect, not a design question, so re-scoping it is a reviewer re-scope and NOT a re-decision of the rename the owner already made. `test_aae8_...` now asserts the `original` warn is the ONLY residue, which fails in BOTH directions: red if zkm-scan regresses, and red once core registers `original` (at which point tighten it back to `== []`). The item needs no meeting and is executor-ready.
  - **The 2026-10-23 handback gate is DISCHARGED and the lane restored to `[ROUTINE]` (review 2026-10-24)**. The handback was correct about the facts and wrong about the route: `test_1686_namespaced_key_tracks_the_real_length` really was unsatisfiable, but because its own FIXTURE ended in a space while `_ocr_image` returns `image_to_string(...).strip()` -- 739 vs 740. That is a spec-authoring defect the reviewer fixes (review.md 5, re-scope), not an owner decision, so `route:decision-gate` was the wrong classification and no /meeting is needed. The fixture is now `" ".join(["Line of OCR output."] * 37)` (739 chars, no trailing whitespace); the assertion logic is UNCHANGED. Positive control run by the reviewer: with the single `_emit_md` key rename applied and nothing else, all five `roadmap:1686` tests AND `test_aae8_...` go green and the only residual failure is `tests/test_convert.py::test_convert_creates_md_with_correct_frontmatter`, the consumer this item's Acceptance already names. The rename was then reverted; the item is open, executor-ready and one session's work.

- [x] [ROUTINE] **Re-mint the colliding item token (formerly `f7d3`) as `id:9ed738`** <!-- id:2e8ccb -->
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
