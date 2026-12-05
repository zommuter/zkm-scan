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

- [ ] **id:2e8ccb -- the RED spec bans live old-token references by requiring the word
  "formerly", not by allowlisting files.** Any line anywhere in the tracked
  `*.md`/`*.py`/`*.yaml`/`*.feature` set that mentions the retired token must also
  contain "formerly", or `test_2e8ccb_surviving_old_token_mentions_are_provenance`
  goes red. Exempt: the append-only `RELAY_LOG.md` / `CHANGELOG.md` (rewriting them
  would falsify a past session's record, and the inbound forbids it) and
  `docs/ledger-notes/2e8ccb.md`. I chose this over a file allowlist deliberately
  (id:856b: a path-keyed exemption stops applying the moment `archive-closed.sh` moves
  the closed item from `ROADMAP.md` into `ROADMAP.archive.md`, flipping a spec that was
  green at close to red at integrate on the item's own description). **Confirm** you
  want that constraint to persist after the item closes: it is a durable wording rule
  on any future prose in this repo that discusses the old token, and the alternative is
  to delete the spec at close and keep no guard at all. <!-- id:2e8ccb -->

- [ ] id:5e83 -- ROADMAP is DRAINED (0 open items) as of 2026-10-24, and the ONLY remaining open ledger item in this repo is id:5e83, which is `[INPUT - access]`: moving 26 legacy checkpoint tags from `refs/tags` to `refs/relay/ckpt` is all remote-ref mutation and only the owner can perform it. No executor work is left, so the relay will keep routing this repo to HANDOFF (author new work) or idle. **Your call**: either run id:5e83 yourself (detail: `docs/ledger-notes/5e83.md`), or decide zkm-scan is feature-complete for now and let it idle. New relay-doctor finding this window, surfaced per review.md 4b; it is a consequence of the drain, not a defect. **Update 2026-12-05 (handoff):** the "0 open items / no executor work left" premise no longer holds -- id:2e8ccb is now open, [ROUTINE] and specced, so the repo has one dispatchable unit. The id:5e83 question itself is unchanged and still only yours to answer. **Update 2026-12-05 (review):** id:2e8ccb is now CLOSED and verified green, so the ROADMAP is DRAINED again (0 open items) and id:5e83 is once more the only open ledger item in this repo. The question itself is unchanged and still only yours. <!-- id:5e83 -->

- [ ] **59 persisting relay-doctor findings present (not re-boxed); revisit when convenient** -- updated 2026-12-05; ids: id:ddb9, id:2d17, id:5e83, id:053871, id:93d453, id:9ff5, id:129a, id:ffdd44, id:ba95, id:d4b2, id:4484, id:6e8093, id:cfe7e1, id:678e, id:2c88, id:04d6; 47 without an id; see them in full: `~/.claude/skills/relay/scripts/relay-doctor.sh "$(pwd)"` (review.md 4b, owner-ratified 2026-10-08, decision 33) <!-- relay-doctor-persisting -->
