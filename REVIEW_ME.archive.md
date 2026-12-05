# REVIEW_ME archive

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

- [x] **id:2e8ccb -- the replacement token is SIX hex digits, not this repo's four.**
  The inbound routed:2a77 says "mint a fresh token at your repo's width", and every
  other id here (6913, 8810, f416, 390f, 5e83) is four-wide. I minted `id:9ed738`
  from the shared allocator (`meeting/append.sh new-ids 1`) anyway, which now hands
  out six, and wrote the ROADMAP item to forbid hand-trimming it. **Confirm** that
  reading: the allocator is the only thing that can promise fleet-wide freedom from
  exactly the collision this item exists to repair, so trimming its output to four to
  match local house style would re-expose the item to the failure it is fixing. The
  cost of my reading is a repo with mixed-width ids -- though the mixing predates it,
  since the inbound item id:2e8ccb is itself six-wide. If you would rather have a
  four-wide token, that is a one-line change to the ROADMAP item plus the three spec
  tests, and the new token must then be checked against the whole fleet by hand.
  <!-- id:2e8ccb -->

  RESOLVED by the ratified source, not by reviewer judgment: dotclaude-skills docs/meeting-notes/2026-10-08-1515-decision-brief-backlog.md D27 states verbatim "Re-mints use the 6-hex width", so 6-wide id:9ed738 is what the owner already ratified. The inbox line routed:2a77 paraphrased it as "mint a fresh token at your repo width" -- that restatement DRIFTED from the decision it cited; the decision wins. No change to the token or the spec (review 2026-12-05).
