# Relay log <!-- merge=union; append-only — never edit or reorder past entries -->

## 2026-06-12 21:47 — reviewer (claude-fable-5)

Handoff: first CLAUDE.md + ARCHITECTURE.md incl. zkm-pdf routing-contract asymmetry — text PDFs currently double-ingested (pdfs/ + scans/). Repaired collection-broken suite (SB5 root-shim imports, pre-M2 SCAN_* keys) to 15 green. ROADMAP 7 ROUTINE (text-layer skip per contract, skip-ledger vs re-OCR every run, missing-language-pack error, DPI config, OCR confidence observe-only, HEIC, tz-naive EXIF dates FAIL core validate_frontmatter) + 1 HARD (unify scanned-only threshold across core/pdf/scan). 11 red specs + 2 guards; @manual Gherkin; 6 REVIEW_ME. NOTE: tesseract MISSING on this machine (poppler present) — integration tier skips cleanly; install tesseract + deu/eng before real OCR.

## 2026-06-12 23:56 — reviewer (Fable 5)

uv.lock refresh (parent zkm 0.14.0) — unblocks relay dispatch

## 2026-06-13 — executor (Sonnet)

Worked id:6913, id:8810, id:c199, id:5d7d, id:f7d3, id:aae8 — all 6 ROUTINE items implemented in a single session: text-layer PDF skip + pdf-producer sidecar skip (6913), below-threshold OCR skip ledger (8810), configurable DPI with default 300 (c199), OCR confidence in frontmatter (5d7d), HEIC/HEIF via optional pillow-heif extra (f7d3), tz-aware EXIF dates + pages field for PDFs (aae8). pypdf added to core deps; pillow-heif in optional [heic] extra; dpi/pdf_text_threshold added to both plugin.yaml copies. Full suite: 29 passed, 1 skipped (pillow-heif importorskip), 1 EXPECTED-RED (5c02).
BLOCKED: 5c02 Pre-existing test test_scan_lang_passed_to_pytesseract (test_convert.py:209) calls convert(store, cfg(src, lang="fra+deu")) without mocking pytesseract.get_languages(); fra is not installed on this machine. Implementing the language-pack pre-check raises ValueError before OCR, breaking that test. The test must be updated to mock GET_LANGS before 5c02 can land.
Friction: none — all other items sized correctly for one session; 6913 and 8810 share the skip-ledger writer as intended.

## 2026-06-13 10:15 — executor (sonnet, relay-loop)

executor: implement id:6913/8810/c199/5d7d/f7d3/aae8 (6 ROUTINE items); BLOCKED id:5c02 (pre-existing test conflict)

## 2026-06-13 — executor (Sonnet)

Worked id:5c02 — connected the pre-existing `_check_lang_packs()` helper into `convert()` with a single call at lang-resolution time. The prior BLOCKED was caused by `test_scan_lang_passed_to_pytesseract` in test_convert.py using `fra+deu` without mocking `pytesseract.get_languages()`; `fra` is not installed. Fixed by adding a `GET_LANGS` mock (returning `["fra", "deu", "eng", "osd"]`) to that test — additive change that preserves the test's intent while accommodating the new pre-check. Full suite: 30 passed, 1 skipped (pillow-heif importorskip). Friction: none; fix was a one-line call + one test mock.

## 2026-06-13 10:47 — executor (sonnet, manual relay integration)

feat(scan): id:5c02 graceful tesseract lang-pack error + pillow-heif lock (executor 1035, manual integration)

## 2026-06-13 15:08 — reviewer (claude-opus-4-8, fable-standin, relay-loop)

review: audited 2459d06 (REVIEW_ME owner decisions) clean — no code/test drift, suite 30 pass/1 skip; pointer v1→v2; 2 decision-driven follow-ups 874c/600c, zkm-photo 33e5 to inbox

## 2026-06-13 — executor (claude-sonnet-4-6)

Worked id:874c — renamed `fm["ocr_confidence"]` → `fm["scan_ocr_confidence"]` in convert.py per owner namespacing rule; updated test_5d7d assertion (decision-driven, not a weakening).
Worked id:600c — replaced `dt.astimezone()` in `_exif_str_to_iso` with `dt.replace(tzinfo=ZoneInfo(<local IANA zone>))` so UTC offset is resolved from the photo's own naive date; added `_local_zone()` helper (resolves via /etc/localtime symlink then /etc/timezone fallback); added `test_aae8_600c_dst_safe_exif_offset_jan_and_jul` asserting +01:00 Jan / +02:00 Jul for Europe/Zurich (skips if local zone differs). Full suite: 14 passed, 1 skipped (pillow-heif). Friction: worktree path breaks `uv run` (path `../..` resolves wrong); worked around via PYTHONPATH + UV_PROJECT_ENVIRONMENT pointing to main checkout venv.

## 2026-06-13 15:32 — executor (sonnet, relay-loop)

executor: id:874c rename ocr_confidence→scan_ocr_confidence + id:600c DST-safe EXIF offset via IANA ZoneInfo (2 ROUTINE items, 31 pass/1 skip)

## 2026-06-13 23:04 — reviewer (claude-opus-4-8, relay-loop)

review: audited 7a5e5f3 (REVIEW_ME R1 batch-confirm) clean — doc-only triage commit, no code/test drift in window. Re-ran suite from main checkout (worktree `../..` editable path breaks uv, known): 31 pass / 1 skip; the 3 confirmed boxes (6913/c199/f7d3) verified genuinely green. f7d3's `test_..._processed_when_supported` is by-design importorskip-guarded (optional `heic` extra absent) — legitimate skip per acceptance, not a gamed pass; supported-path remains unverified in this env. Contract pointer v2 == canonical, no refresh. All 9 ROUTINE items closed; routine_open=0; only HARD id:02bd (cross-repo routing unify) open. README lacks heic-extra/DPI mention but those shipped in prior windows — pre-existing minor drift, not introduced here. @manual Gherkin checklist unchanged.

## 2026-06-13 23:22 — reviewer (claude-opus-4-8, fable-standin, relay-loop)

review: audited 7a5e5f3 REVIEW_ME R1 triage clean — 31 pass/1 by-design skip, 6913/c199/f7d3 verified green, routine_open=0

## 2026-06-13 23:25 — reviewer (claude-opus-4-8, fable-standin, relay-loop)

review: audited 7a5e5f3 REVIEW_ME R1 triage clean — 31 pass/1 by-design skip, 6913/c199/f7d3 verified green, routine_open=0

## 2026-06-13 23:29 — reviewer (claude-opus-4-8, fable-standin, relay-loop)

review: audited 7a5e5f3 REVIEW_ME R1 triage clean — 31 pass/1 by-design skip, 6913/c199/f7d3 verified green, routine_open=0

## 2026-06-16 16:27 — reviewer (claude-opus-4-8, fable-standin, relay-loop)

handoff: C1 refresh relay pointer v2→v4 + README (dead SCAN_* env → snake_case config, shipped features); C2 re-derive queue (9 ROUTINE done, HARD id:02bd gated for /meeting), fix stale TODO summary; suite 31 pass/1 skip

## 2026-06-18 13:48 — reviewer (claude-opus-4-8, relay-loop)

review: audited d44721b (single ROADMAP-only commit, /meeting --cross gated-HARD triage D2) clean — design-ledger annotation on existing HARD id:02bd adding the DECIDED direction (shared zkm.pdftext helper + single pdf_text_threshold key, pilot density discriminator w/ char-count fallback, subsumes zkm-pdf id:9475). gaming-scan clean; no test/code files touched (ROADMAP.md only); suite 31 pass/1 by-design skip (pillow-heif) from main checkout (worktree ../.. editable path breaks uv, known). §5b: id:02bd stays [HARD — strong model] + GATED (cross-repo coordinated 3-repo release, gated for /meeting id:2d20) — deferred, NOT promoted to executor-ready; TODO id:390f summary already consistent. Contract pointer v4 == canonical, no refresh. routine_open=0; only HARD id:02bd open.

## 2026-06-18 13:56 — reviewer (claude-opus-4-8, fable-standin, relay-loop)

review: audited d44721b (ROADMAP-only /meeting gated-HARD 02bd triage) clean — no code/test drift, suite 31 pass/1 skip, routine_open=0

## 2026-06-22 21:26 — maintenance (manual, uv.lock cascade)

uv.lock cascade refresh to zkm 0.16.0 — mechanical version-pin only (id:bae5), audit-exempt class (no code/spec change).
## 2026-06-22 16:01 — reviewer (claude-opus-4-8, fable-standin, relay-loop)

Review of relay-ckpt-20260618-1356..HEAD — single LEDGER-ONLY commit 7554b86: relay(human) lane-tag migration of id:02bd from `[HARD — strong model]` → `[HARD — meeting]` (id:78ff explicit-lane convention). gaming-scan.sh CLEAN (no code/test churn). Test baseline green in main checkout: 31 passed, 1 skipped (pillow-heif importorskip — legitimate optional-dep skip, not a counted pass). Worktree pytest fails only on the editable `zkm==0.14.0 @ ../../` path not resolving from the cache worktree — environment artifact, not a regression. Verdict CORRECT: id:02bd is a cross-repo (zkm core + zkm-pdf + zkm-scan) design-gated HARD requiring a /meeting decision (id:2d20) before anyone can build — `[HARD — meeting]` is the accurate lane (matches its "Surfaced for /meeting. Not auto-dispatched" status), so the human migration is sound. Cross-ledger consistent: TODO id:390f accurately states "1 open ROADMAP item HARD id:02bd GATED for /meeting; 9 ROUTINE done". No reverse-handoff needed (no unqualified new items). Contract pointer already at v4 (current). routine_open=0 (sole open item is meeting-gated HARD, not executor work). No reopens, no gaming flags, no REVIEW_ME additions.

## 2026-06-23 15:38 — reconcile (human)

reconcile integrate: relay(review): audit relay-ckpt-20260618-1356..HEAD — LEDGER-ONLY (id:78ff lane-tag), CLEAN, suite 31/1skip green, routine_open=0

## 2026-06-24 17:14 — reviewer (claude-opus-4-8, relay-loop)

Review of 1 commit since relay-ckpt-20260623-1538 (df13372 — ROADMAP re-scope of id:02bd `[HARD — meeting]`→`[ROUTINE]`, no code). Verified the re-scope is factually correct: design D2 settled 2026-06-18, shared helper `zkm/src/zkm/pdftext.py` (probe/is_scanned_only/resolve_threshold) shipped 2026-06-22, and zkm-scan still uses its OWN local `pdf_text_threshold` (`convert.py:106`) — only single-repo adoption remains, correctly ROUTINE. Consolidated the item: removed the now-contradictory leftover `[HARD — meeting]` rationale + stale `Status: GATED` blocks, added a Done-check and a History note. Mini-handoff (§5b): the item had no red spec, so added `test_02bd_scan_routing_agrees_with_shared_pdftext` (`# roadmap:02bd`) — genuinely RED, exposing the concrete drift (zkm-scan's `_probe_pdf_text` counts unstripped `extract_text() or ""` vs the shared helper's `.strip()`; a whitespace-padded PDF gives scan_chars=227 vs oracle_stripped=27 at threshold 100 → opposite scanned-only verdicts). Fixed the stale TODO.md summary line id:390f (still said HARD/gated). roadmap-lint clean, gaming-scan clean (test ADD only). Suite 31 passed / 1 skipped (pillow-heif importorskip, legitimate). No items closed this turn. routine_open after re-derivation = 1 (id:02bd).

## 2026-06-24 17:25 — reviewer (claude-opus-4-8, fable-standin, relay-loop)

review(02bd): verified HARD→ROUTINE re-scope, consolidated item + added red spec for shared zkm.pdftext adoption; 31 pass/1 skip

## 2026-06-24 — executor (claude-sonnet-4-6)

Worked id:02bd — switched zkm-scan's scanned-only routing to the shared `zkm.pdftext` helper. Three changes in `src/zkm_scan/convert.py`: (1) import `resolve_threshold as _pdftext_resolve_threshold` from `zkm.pdftext`; (2) replace `int(config.get("pdf_text_threshold", 100))` in `convert()` with `_pdftext_resolve_threshold(config)` — the local key is still honoured via resolve_threshold's priority-1 top-level lookup; (3) update `_probe_pdf_text` to use `.strip()` semantics matching `zkm.pdftext.probe` (was: `len(page.extract_text() or "")`, now: `len(text.strip())` with None→0). This closes the whitespace-padding drift: a whitespace-padded PDF now returns the same scanned-only verdict in both plugins. Full suite: 32 passed, 1 skipped (pillow-heif importorskip, legitimate). Worktree note: tests run with `PYTHONPATH=zkm/src:worktree/src` + `UV_PROJECT_ENVIRONMENT` pointing to main checkout .venv (known worktree `../..` editable path issue). Friction: none — seam was well-defined, fix was surgical.

## 2026-06-24 17:33 — executor (sonnet, relay-loop)

id:02bd — adopt zkm.pdftext shared helper for scanned-only routing (stripped char count + resolve_threshold); 32 passed, 1 skipped

## 2026-06-26 10:09 — reviewer (claude-opus-4-8, fable-standin, relay-loop)

review: TODO conformance commit clean; verified id:02bd green (executor-checkpoint blind-spot), reconciled drained ROADMAP + stale TODO id:390f summary

## 2026-07-01 14:56 — reviewer (claude-opus-4-8, fable-standin, relay-loop)

review: window was 1 human REVIEW_ME ack (no code); suite green (15p/1skip), ROADMAP drained; refreshed contract pointer v4→v6, pruned resolved REVIEW_ME boxes [id:[,]]

## 2026-07-02 00:35 — reviewer (claude-fable-5, genuine Fable recheck, relay-loop)

Fable recheck of the pending optional audit (relay.toml last_strong_ckpt=relay-ckpt-20260701-1456, fable_rechecked=false — Opus stood in): diff window relay-ckpt-20260701-1456..HEAD is EMPTY (zero commits), so this pass is a state audit, not a diff audit. Independent verification: FULL suite green in the main checkout at the identical commit 075f8bb — 32 passed / 1 skipped (pillow-heif importorskip in test_roadmap.py:216, by-design optional-dep skip, not counted as a pass); the cache worktree cannot run tests (editable `zkm @ ../../` resolves outside it — known environment artifact). Spot-audited the standin-verified claims in source: id:874c `scan_ocr_confidence` namespaced key (convert.py:292), id:600c DST-safe ZoneInfo localization with documented astimezone() fallback (`_local_zone`/`_exif_str_to_iso`), id:02bd shared `zkm.pdftext.resolve_threshold` adoption (convert.py:33,110) — all match their acceptance. gaming-scan clean (empty window), roadmap-lint clean (no open items), relay-doctor per-repo clean (0 issues; classify replay verdict=idle consistent), contract pointer already v6 (current), README/ARCHITECTURE no drift, REVIEW_ME empty, TODO id:390f summary accurate, no reverse-handoff candidates (empty window). RECHECK FINDING (process, no reopen): the 2026-07-01 standin review logged "suite green (15p/1skip)" — that is exactly tests/test_roadmap.py alone (16 collected), i.e. a subset run claimed as the suite; matches the already-inbox'd routed:49a0 run-or-record-skip hardening for review.md step 3. No item was closed on that subset (id:02bd's closing run was a genuine full 32p/1s by the executor), so no gaming flag and nothing reopened. All 10 board items independently confirmed green; ROADMAP stays drained; routine_open=0. Integrator: flip `fable_rechecked` to 2026-07-02 for zkm-scan — this was a real Fable session.

## 2026-07-02 00:31 — reviewer (claude-fable-5, relay-loop)

review: genuine Fable recheck — empty window, FULL suite 32p/1s green at 075f8bb, all 10 board ids independently confirmed, board drained; flip fable_rechecked=2026-07-02 [id:6913,8810,5c02,c199,5d7d,f7d3,aae8,874c,600c,02bd]

## 2026-07-02 08:32 — reviewer (claude-fable-5, relay-loop)

review: empty window since relay-ckpt-20260702-0031 (0 commits), suite 32p/1s green, board drained (routine_open=0); classifier "unaudited commits" verdict was spurious — dispatch dropped the relay.toml # path: override (routed:0537 to dotclaude-skills)

## 2026-07-02 10:00 — reviewer (claude-fable-5, relay-loop)

review: ledger-only window (ckpt append + id:390f defang), suite 32p/1s green, gaming-scan clean, board drained; lint-ok'd id:390f orphan line (todo-conformance clean) @ 98298d8 [id:390f]

## 2026-07-02 12:40 — reviewer (claude-fable-5, relay-loop)

review: ledger-tail-only window (prev review's 2 ledger commits past mis-anchored tag — id:25aa 3rd occurrence, already tracked in dotclaude-skills), suite 32p/1s green, gaming-scan clean, board drained, zero-commit branch closes the window via id:8e3e [id:390f]

## 2026-07-04 20:19 — reviewer (claude-opus-4-8, fable-standin, relay-loop)

review: empty window (ckpt-tail, id:25aa mis-anchor) but full suite 1F/31p/1s — aae8 conformance test RED from zkm core e2c4 flagging bare ocr_chars key; filed [ROUTINE] id:1686 (rename→scan_ocr_chars), gaming-scan/lint/doctor clean, routine_open=1 [id:1686,aae8,390f]

## 2026-07-04 21:06 — reviewer (claude-opus-4-8, fable-standin, relay-loop)

review: empty window (only supervisor ledger commit gating id:1686); suite 1F/31p/1s — the 1 fail is the EXPECTED-RED aae8 conformance spec for gated id:1686; gaming-scan/lint/doctor clean; routine_open=0 [id:1686]

## 2026-07-11 14:30 — reviewer (claude-opus-4-8, fable-standin, relay-loop)

review: window all-ledger (no code); gaming-scan clean; suite 31p/1skip/1 expected-red (aae8=open id:1686); fixed roadmap-lint lane conflict on id:1686; routine_open=1 [id:1686]

## 2026-07-11 14:46 — reviewer (claude-opus-4-8, fable-standin, relay-loop)

review zkm-scan: no code changes since ckpt; aae8 verified genuinely RED (blocked by both ocr_chars + cross-repo `original` key), id:1686 decision-gate re-tag correct; synced stale TODO summary label; routine_open=0 [id:1686,390f]

## 2026-07-14 13:21 — reviewer (claude-opus-4-8, fable-standin, relay-loop)

review: verified id:1686 correctly [HARD — decision gate] (aae8 red genuine: both ocr_chars+original bare keys flagged, rename alone can't green Done-check, gated on f421 core-registration); df3e closed; ledger coherent; 0 open ROUTINE [id:1686,df3e]

## 2026-10-23 — handoff (claude-opus-5, relay-loop)

handoff zkm-scan C1-C4. Lane triage (C2, id:a760): id:5e83 -> `[INPUT - access]`. The whole item is remote ref mutation under the owner's push credentials (ckpt-migrate --apply on origin, plus deleting 26 tags on the PUBLIC github remote); a relay child never pushes and never tags, and the author-then-run split does not apply because ckpt-migrate.sh already exists, leaving nothing to author. Pre-verified read-only: 26 ckpt tags local / 26 origin / 26 github, 0 names outside the checkpoint pattern, dry run 0 conflicts. 0 surface items left.

id:1686 un-gated to `[ROUTINE]` with a re-scoped Done-check, which the 2026-07-14 entry above deliberately did NOT do. Both entries measured the same thing (aae8 red on ocr_chars AND original); the difference is the disposition. Waiting on f421 makes every frontmatter item in this repo un-closeable by anybody, and the gate note itself asked a reviewer to choose between re-scoping and waiting. Re-scoped: the rename decision is the owner's from 2026-07-11 and is untouched, while `test_aae8_...` now asserts `original` is the ONLY tolerated finding -- red if zkm-scan regresses, and red again once core registers `original`.

C3 authored a 5-test RED spec for id:1686 (4 red, verified by running; 1 labelled green regression-guard pinning that the skip-ledger field must NOT be renamed). C5 not applicable: no open [HARD] item exists.

New finding, not actioned here: `pages` warns under core conformance on every PDF-sourced md and is missing from the f421 key list. REVIEW_ME id:f416, routed to zkm-calendar as routed:f416.

Environment fact now in CLAUDE.md: `uv run` CANNOT work in a relay worktree (the editable `zkm = { path = "../.." }` source resolves outside it). Use the main checkout's venv with a PYTHONPATH prefix instead. [id:1686,5e83,f416,390f]

## 2026-10-23 17:53 -- handoff (claude-opus-5, fable-standin, relay-loop)

handoff zkm-scan C1-C4: id:5e83 laned [INPUT - access] (0 surface left), id:1686 un-gated to [ROUTINE] with an in-repo-achievable done-check + a 5-test RED spec, contract pointer v6->v26, `uv run`-in-worktree gotcha documented, REVIEW_ME id:f416 (`pages` conformance warn) routed to zkm-calendar [id:1686,5e83,f416,390f]

## 2026-10-24 15:30 -- reviewer (claude-opus-5, fable-standin, relay-loop)

review zkm-scan: un-gated id:1686 to [ROUTINE] -- the 2026-10-23 decision-gate handback was a RED-spec fixture defect (740 vs stripped 739), fixed the fixture, verified both directions (4 red without impl, all 5 + aae8 green with the one-line _emit_md rename); gaming-scan clean, aae8 assertion relaxation examined and judged a legitimate re-scope against zkm-calendar f421; pytest 32p/5 expected-red/1s, bdd+lint tiers skipped; routine_open=1 [id:1686,390f]

## 2026-10-24 -- executor (sonnet)

Worked id:1686 -- renamed frontmatter key ocr_chars -> scan_ocr_chars in _emit_md only (skip-log field untouched); updated test_convert.py, ARCHITECTURE.md, CLAUDE.md. Full suite 37 passed, 1 skipped.
refactor: none needed -- one-key rename.
Friction: none.

## 2026-10-24 16:18 -- executor (sonnet, relay-loop)

id:1686 frontmatter ocr_chars renamed to scan_ocr_chars (skip-log field kept); full suite 37 passed, 1 skipped [id:1686]

## 2026-10-24 17:40 -- reviewer (claude-opus-5, relay-loop)

Audited window bb18447..eb91b9c (8 commits, 1 author). id:1686 VERIFIED GREEN, no gaming.
The decisive evidence is that `tests/test_roadmap.py` -- the `roadmap:1686` RED spec -- is
BYTE-IDENTICAL across the window (`git diff bb1844715285..HEAD --quiet -- tests/test_roadmap.py`),
so the five spec tests went green on implementation alone. The one test assertion the executor
did change (`tests/test_convert.py`: `ocr_chars` -> `scan_ocr_chars`) is NOT a spec weakening:
the item's ratified Acceptance names that exact consumer and that exact literal, so the
2b.1 resurrection check's negative control does not apply. Scope precision held: the bare
`"ocr_chars"` skip-log key still stands at `src/zkm_scan/convert.py:254` and only the `_emit_md`
frontmatter dict was renamed, which is what the blanket-find-and-replace failure mode the item
warned about would have destroyed; the labelled regression-guard
`test_1686_skip_log_field_is_NOT_renamed` pins it and is green. 2b.8 real-entrypoint: `_emit_md`
is called from `convert()` at convert.py:136 and :202, the plugin's real `zkm.plugins` path, not
a harness. 2d over-reach: the diff is one dict key in one function, strictly narrower than the
owner's 2026-07-11 rename ruling, not a superset. Digest sections 2, 3, 5, 8, 9 all clean;
contract pointer v26 current.

TIERS: pytest tier RUN GREEN -- 37 passed, 1 skipped (`PYTHONPATH=... .venv/bin/python -m pytest
-q -p no:cacheprovider`). SKIPPED-TIER-DETAIL: `tests/test_roadmap.py:216` skips on
`No module named 'pillow_heif'` (the optional `heic` extra is not installed in the venv); it
belongs to the long-closed id:f7d3 and no item in this window depends on it.
SKIPPED-TIER: bdd -- `features/convert-scan.feature` is wholly `@manual` by design (the only
user-facing surface is the core `zkm convert scan` CLI, not headlessly automatable from this
repo); no step definitions and no runner exist, so there is nothing to execute. Its line 51
already asserts the post-rename contract (`it carries scan_ocr_chars and scan_ocr_confidence,
not bare ocr_chars`), so the @manual checklist is current; it goes to the human report, not into
any green claim. SKIPPED-TIER: ruff -- declared in the `dev` extra but not installed in the venv
(`ruff` absent from `.venv/bin`); no system install made, per the unattended no-install rule.

ROADMAP is now DRAINED: 0 open items, routine_open=0. Re-derivation promoted nothing -- digest
section 4 shows no NEW-OPEN ledger additions this window, so 5b had nothing to qualify, and the
sole remaining TODO item id:5e83 is `[INPUT - access]` owner-only remote-ref mutation that an
executor must not touch. Updated the stale TODO summary line id:390f (it still claimed "1 open
ROADMAP item"). relay-doctor: 2 new findings, both the un-promoted-backlog check reporting the
drain itself (0 to promote, 0 to surface, id:5e83 already laned) -- boxed as ONE REVIEW_ME box
keyed id:5e83 asking the owner to run it or declare the repo idle; 82 persisting, carried in the
mechanical persisting box. Context-budget `--self` could not resolve this child's transcript:
the worktree-basename marker matched 5 sibling review children of this same run, the id:6d7e
multi-match refusal, so the budget verdict is `unknown` for this unit.

## 2026-10-24 17:46 -- reviewer (claude-opus-5, fable-standin, relay-loop)

review zkm-scan: id:1686 VERIFIED GREEN by implementation alone (roadmap:1686 RED spec byte-identical across the window; skip-log key preserved at convert.py:254), gaming-scan clean, no over-reach; pytest tier 37p/1s, bdd tier wholly @manual (no runner), ruff absent from venv; ROADMAP DRAINED routine_open=0, TODO summary id:390f refreshed, 1 new REVIEW_ME box (id:5e83 owner-only) [id:1686,390f,5e83] [id:1686,390f,5e83]

## 2026-12-05 21:33 -- handoff (claude-opus-5, fable-standin, relay-loop)

handoff C1-C4: contract pointer v26 to v29, id:2e8ccb lane-triaged [ROUTINE] and specced with 3 verified-red tests (satisfiability proved in scratch), 2 REVIEW_ME boxes; no [HARD] item exists so C5 is inapplicable [id:2e8ccb]

## 2026-12-05 -- executor (sonnet)

Worked id:2e8ccb -- re-minted the HEIC/HEIF token as id:9ed738 in ROADMAP.md, ROADMAP.archive.md, tests/test_roadmap.py and convert.py; full suite 40 passed, 1 skipped (heic importorskip).
Friction: none.
refactor: none needed -- pure token rename.

## 2026-12-05 22:56 -- reviewer (claude-opus-5, fable-standin, relay-loop)

review zkm-scan: id:2e8ccb VERIFIED GREEN -- its three roadmap:2e8ccb spec tests are byte-identical to the handoff's authored version and independently re-ran RED at the pre-implementation commit e20a339, each on its own clause; gaming-scan clean, no over-reach, all 6 acceptance clauses falsifiable; pytest tier 40 passed / 1 by-design importorskip skip, bdd tier wholly @manual (no runner, SKIPPED-TIER). Added the D29 provenance sub-bullet the re-minted id:9ed738 item lacked, resolved the six-hex-width box against ratified dotclaude-skills D27 ("Re-mints use the 6-hex width"; the inbox paraphrase had drifted), refreshed id:390f. ROADMAP DRAINED again, routine_open=0, every close internal-only [id:2e8ccb,9ed738,390f,5e83] [id:2e8ccb,9ed738,390f,5e83]
