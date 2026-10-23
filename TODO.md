# zkm-scan TODO

Tactical ledger for this plugin lives in the central zkm ledger (`~/src/zkm/TODO.md`); executor work items live in [ROADMAP.md](ROADMAP.md). <!-- lint-ok: file-purpose preamble -->

- Relay: 1 open ROADMAP item -- id:1686 [ROUTINE] (rename the `ocr_chars` frontmatter key to `scan_ocr_chars`; decision-gate discharged and done-check re-scoped by handoff 2026-10-23, RED spec authored). id:df3e is CLOSED (folded into zkm-calendar id:f421). The prior 10 ROUTINE items remain done. <!-- id:390f --> <!-- lint-ok: status summary, not a work item (defanged 2026-07-02) -->
- [ ] [INPUT - access] [INBOUND routed:37b8 from dotclaude-skills 2026-10-01] **Move the 26 legacy relay/fable checkpoint TAGS out of `refs/tags` into `refs/relay/ckpt`** (hygiene: `git describe --tags` otherwise reports a checkpoint instead of a release) -- needs the owner: it is all remote ref mutation, including deleting 26 tags on the PUBLIC github remote. Pre-verified + exact commands: `docs/ledger-notes/5e83.md` <!-- id:5e83 -->
