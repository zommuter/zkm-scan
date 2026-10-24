# Changelog

<!-- DERIVED at relay integrate from existing relay state (report.summary + worked ids) by
     relay/scripts/changelog-append.sh (id:b8fa). Newest release first; never hand-edit or
     reorder past buckets. RELEASE-bucketed by version (## vX.Y.Z — DATE): the reviewer's bump
     at integrate (id:e647) supplies the version. Started from now; history is NOT backfilled
     (per-close tags are unrecoverable). Design: dotclaude-skills
     docs/meeting-notes/2026-07-17-1541-semver-trigger-and-fleet-changelog.md (D2/D4). -->

## v0.4.0 -- 2026-10-24

- id:1686 frontmatter ocr_chars renamed to scan_ocr_chars (skip-log field kept); full suite 37 passed, 1 skipped (id:1686)

## v0.3.2 -- 2026-10-24

- review zkm-scan: un-gated id:1686 to [ROUTINE] -- the 2026-10-23 decision-gate handback was a RED-spec fixture defect (740 vs stripped 739), fixed the fixture, verified both directions (4 red without impl, all 5 + aae8 green with the one-line _emit_md rename); gaming-scan clean, aae8 assertion relaxation examined and judged a legitimate re-scope against zkm-calendar f421; pytest 32p/5 expected-red/1s, bdd+lint tiers skipped; routine_open=1 (id:1686,390f)

## v0.3.1 -- 2026-10-23

- handoff zkm-scan C1-C4: id:5e83 laned [INPUT - access] (0 surface left), id:1686 un-gated to [ROUTINE] with an in-repo-achievable done-check + a 5-test RED spec, contract pointer v6->v26, `uv run`-in-worktree gotcha documented, REVIEW_ME id:f416 (`pages` conformance warn) routed to zkm-calendar (id:1686,5e83,f416,390f)
