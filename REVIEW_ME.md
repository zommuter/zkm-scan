# Human review queue <!-- budget: 15 min -->

Judgment calls encoded in red tests — confirm or correct the interpretation.
Max ~10 open boxes; the reviewer prunes resolved ones each review turn.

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

- [ ] id:5e83 -- ROADMAP is DRAINED (0 open items) as of 2026-10-24, and the ONLY remaining open ledger item in this repo is id:5e83, which is `[INPUT - access]`: moving 26 legacy checkpoint tags from `refs/tags` to `refs/relay/ckpt` is all remote-ref mutation and only the owner can perform it. No executor work is left, so the relay will keep routing this repo to HANDOFF (author new work) or idle. **Your call**: either run id:5e83 yourself (detail: `docs/ledger-notes/5e83.md`), or decide zkm-scan is feature-complete for now and let it idle. New relay-doctor finding this window, surfaced per review.md 4b; it is a consequence of the drain, not a defect. <!-- id:5e83 -->

- [ ] **82 persisting relay-doctor findings present (not re-boxed); revisit when convenient** -- updated 2026-10-24; ids: id:ddb9, id:2d17, id:5e83, id:95b7, id:2b9b, id:0eb9, id:5d99, id:04ec, id:0d9d, id:2b4b, id:ba95, id:8a76, id:1710, id:678e; 69 without an id; see them in full: `~/.claude/skills/relay/scripts/relay-doctor.sh "$(pwd)"` (review.md 4b, owner-ratified 2026-10-08, decision 33) <!-- relay-doctor-persisting -->
