# Changelog

<!-- DERIVED at relay integrate from existing relay state (report.summary + worked ids) by
     relay/scripts/changelog-append.sh (id:b8fa). Newest release first; never hand-edit or
     reorder past buckets. RELEASE-bucketed by version (## vX.Y.Z — DATE): the reviewer's bump
     at integrate (id:e647) supplies the version. Started from now; history is NOT backfilled
     (per-close tags are unrecoverable). Design: dotclaude-skills
     docs/meeting-notes/2026-07-17-1541-semver-trigger-and-fleet-changelog.md (D2/D4). -->

## v0.4.3 -- 2026-12-05

- review zkm-scan: id:2e8ccb VERIFIED GREEN -- its three roadmap:2e8ccb spec tests are byte-identical to the handoff's authored version and independently re-ran RED at the pre-implementation commit e20a339, each on its own clause; gaming-scan clean, no over-reach, all 6 acceptance clauses falsifiable; pytest tier 40 passed / 1 by-design importorskip skip, bdd tier wholly @manual (no runner, SKIPPED-TIER). Added the D29 provenance sub-bullet the re-minted id:9ed738 item lacked, resolved the six-hex-width box against ratified dotclaude-skills D27 ("Re-mints use the 6-hex width"; the inbox paraphrase had drifted), refreshed id:390f. ROADMAP DRAINED again, routine_open=0, every close internal-only [id:2e8ccb,9ed738,390f,5e83] (id:2e8ccb,9ed738,390f,5e83)

## v0.4.2 -- 2026-12-05

- handoff C1-C4: contract pointer v26 to v29, id:2e8ccb lane-triaged [ROUTINE] and specced with 3 verified-red tests (satisfiability proved in scratch), 2 REVIEW_ME boxes; no [HARD] item exists so C5 is inapplicable (id:2e8ccb)

## v0.4.1 -- 2026-10-24

- review zkm-scan: id:1686 VERIFIED GREEN by implementation alone (roadmap:1686 RED spec byte-identical across the window; skip-log key preserved at convert.py:254), gaming-scan clean, no over-reach; pytest tier 37p/1s, bdd tier wholly @manual (no runner), ruff absent from venv; ROADMAP DRAINED routine_open=0, TODO summary id:390f refreshed, 1 new REVIEW_ME box (id:5e83 owner-only) [id:1686,390f,5e83] (id:1686,390f,5e83)

## v0.4.0 -- 2026-10-24

- id:1686 frontmatter ocr_chars renamed to scan_ocr_chars (skip-log field kept); full suite 37 passed, 1 skipped (id:1686)

## v0.3.2 -- 2026-10-24

- review zkm-scan: un-gated id:1686 to [ROUTINE] -- the 2026-10-23 decision-gate handback was a RED-spec fixture defect (740 vs stripped 739), fixed the fixture, verified both directions (4 red without impl, all 5 + aae8 green with the one-line _emit_md rename); gaming-scan clean, aae8 assertion relaxation examined and judged a legitimate re-scope against zkm-calendar f421; pytest 32p/5 expected-red/1s, bdd+lint tiers skipped; routine_open=1 (id:1686,390f)

## v0.3.1 -- 2026-10-23

- handoff zkm-scan C1-C4: id:5e83 laned [INPUT - access] (0 surface left), id:1686 un-gated to [ROUTINE] with an in-repo-achievable done-check + a 5-test RED spec, contract pointer v6->v26, `uv run`-in-worktree gotcha documented, REVIEW_ME id:f416 (`pages` conformance warn) routed to zkm-calendar (id:1686,5e83,f416,390f)
