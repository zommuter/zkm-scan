# Human review queue <!-- budget: 15 min -->

Judgment calls encoded in red tests — confirm or correct the interpretation.
Max ~10 open boxes; the reviewer prunes resolved ones each review turn.

- [x] id:1686 — regression from zkm core e2c4: bare frontmatter key `ocr_chars` now warns
  under `validate_frontmatter` (plugin keys must be `scan_`-prefixed), so
  `test_aae8_exif_date_is_tz_aware_and_conformant` is RED though the zkm-scan window is empty
  (drift arrived via the `zkm==0.16.0` editable dep). Filed [ROUTINE] id:1686 to rename
  `ocr_chars` → `scan_ocr_chars` (frontmatter emission only, not the skip-log field), following
  the same owner flat-namespacing ruling as the closed id:874c. **Confirm** this rename is the
  intended fix (vs. registering `ocr_chars` core-side), given it changes a key already written
  into existing scan stores — same migration posture as 874c, which shipped as [ROUTINE].
  — **human 2026-07-11 (relay human): DECIDED rename in plugin `ocr_chars`→`scan_ocr_chars`
  per id:874c precedent; impl stays open executor work.**
- [ ] id:f416 — `pages` warns under core conformance on EVERY PDF-sourced scan md, and
  it is NOT in the id:f421 sweep's key list. Measured here 2026-10-23: a PDF-sourced md
  produces three `validate_frontmatter` warns — `ocr_chars` (this repo's, fixed by
  id:1686), `original` (known, awaiting core registration) and **`pages`** (new).
  `pages` has the SAME shape as `original`: zkm-pdf emits it too, with uniform meaning
  (total page count of the source document), so the owner's field doctrine points at
  **register core-owned**, not namespace. **Confirm** that reading, because the
  alternative is not symmetric: namespacing would give one concept two spellings
  (`pdf_pages` / `scan_pages`) and make "how many pages was this document" unqueryable
  across the store. Nothing is being changed in zkm-scan on this — it is routed to
  zkm-calendar (f421 lead) via the cross-repo inbox as `routed:f416`, because a single
  plugin cannot register a core key and must not rename ahead of the registration.
  <!-- id:f416 -->
