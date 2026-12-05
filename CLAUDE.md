# zkm-scan — OCR plugin for zkm

OCR-extracts text from scanned-only PDFs and images (tesseract via pytesseract;
poppler via pdf2image for PDF rasterization) and writes one markdown file per
document into the knowledge store. Division of labor: **zkm-pdf takes PDFs with
a text layer, zkm-scan takes scanned-only ones** — see ARCHITECTURE.md §Routing
contract (and the known v0.3.0 asymmetry documented there).

This is one repo of the zkm polyrepo. It normally lives at
`~/src/zkm/plugins/zkm-scan/` inside the core checkout (gitignored by core);
the relative editable dep `zkm = { path = "../.." }` in `pyproject.toml`
REQUIRES that placement — `uv sync` fails if the repo is checked out elsewhere
without a zkm core two levels up.

## Commands

```bash
uv sync                  # dev env (Python 3.11+); resolves zkm core from ../..
uv run pytest            # full suite (unit tests mock tesseract/poppler)
uv run pytest -k 6913    # one roadmap item's done-check (see ROADMAP.md)
uv run ruff check src tests convert.py   # lint (line-length 100, py311)
```

### `uv run` does NOT work in a relay worktree -- use the venv directly

`[tool.uv.sources] zkm = { path = "../..", editable = true }` is a path RELATIVE to
the repo root, so it only resolves when the checkout sits at
`~/src/zkm/plugins/zkm-scan`. In a relay worktree (`~/.cache/relay/worktrees/...`)
`../..` points at the worktree parent directory, and every `uv sync` / `uv run`
fails before collecting a single test:

```
error: Failed to generate package metadata for `zkm==... @ editable+../../`
  Caused by: <HOME>/.cache/relay/worktrees does not appear to be a Python project
```

This is NOT a broken environment and NOT a reason to hand the item back. Run the
suite with the main checkout's already-synced venv, pointed at the worktree's own
sources (the `PYTHONPATH` prefix wins over the editable install of `zkm_scan`, so
the code under test is the worktree's):

```bash
PYTHONPATH="$PWD/src:$PWD/tests" \
  ~/src/zkm/plugins/zkm-scan/.venv/bin/python -m pytest -q -p no:cacheprovider
```

`-p no:cacheprovider` keeps `.pytest_cache` out of the worktree diff. Do NOT edit
`pyproject.toml` to an absolute path to make `uv run` work -- that path is wrong in
the main checkout and breaks every other consumer.

State-modifying manual runs against a real store go through core:
`zkm convert scan` (subject to core's dirty-tree guard — set
`ZKM_BYPASS_DIRTY_CHECK=1` for dev runs, and note the concurrent-run guard
exits 75 if another convert/scrub/index is running).

## System requirements (runtime + integration tests)

- `tesseract` + language packs (default config wants `deu` and `eng`)
- poppler (`pdftoppm`) for PDF input via pdf2image
- Manjaro install: `pamac install tesseract tesseract-data-deu tesseract-data-eng poppler`

Unit tests do NOT need these (everything mocked). Integration tests
(`tests/test_integration_ocr.py`) skip themselves with a clear marker when the
binaries are missing.

## Layout & the dual-copy gotchas

```
convert.py               # SHIM ONLY — re-exports zkm_scan.convert.convert for
                         # filesystem discovery (core injects src/ on sys.path)
src/zkm_scan/
├── __init__.py
├── convert.py           # THE implementation — edit here, never in the shim
└── plugin.yaml          # copy #2 (packaged into the wheel)
plugin.yaml              # copy #1 (filesystem discovery reads this one)
tests/
```

- **Two `plugin.yaml` copies must stay byte-identical** (root = filesystem
  discovery; `src/zkm_scan/` = wheel). A sync-guard test enforces this; when
  you change one, change both.
- **Never put logic in root `convert.py`** — it exists only so core's
  filesystem scan (`plugins/*/plugin.yaml` + `convert.py`) finds the plugin in
  the dev workflow. Wheel installs use the `zkm.plugins` entry point
  (`scan = "zkm_scan"` → core imports `zkm_scan.convert`).
- Tests import `from zkm_scan.convert import ...` and patch
  `zkm_scan.convert.pytesseract` / `zkm_scan.convert._pdf_to_pil_images`.
  Patching the `convert` shim module does nothing.

## Config (bare snake_case keys — M2 convention)

Read from the `scan:` section of `<store>/zkm-config.yaml`; `convert()` receives
the merged dict. Keys are bare snake_case (`source_dir`, `lang`,
`min_text_chars`) — the pre-M2 `SCAN_*` env-style names are dead; do not
reintroduce them. Defaults live both in `plugin.yaml` (documentation/validation)
and as `config.get(..., default)` fallbacks in `convert()` — keep them in sync.

## Behavioral contract

- Two input paths: (1) owned `inbox/` symlinks — CAS sidecar must list a known
  upstream producer (`eml`, `photo`, `scan`), else no-op (plugin-spec
  no-op-on-unowned rule); (2) optional `source_dir` walk → CAS object under
  `originals/scans/` + `inbox/scans/` symlink.
- Output: `scans/YYYY/MM/<date>_<slug>.md`, frontmatter per core schema
  (`zkm.conformance.FRONTMATTER_REQUIRED`) plus `original`, `scan_ocr_chars`,
  `scan_ocr_confidence`, and `pages` for PDF-sourced docs. The non-core keys are
  under a namespacing regime — see ARCHITECTURE.md §Frontmatter key registry
  posture before adding or renaming one.
- Date precedence: EXIF `DateTimeOriginal` (JPEG/TIFF) → file mtime.
- Dedup: SHA-256 of the source file vs `sha256:` frontmatter of existing
  `scans/**/*.md`. Re-runs emit nothing for known content.
- Below `min_text_chars` OCR output → no md, and the sha is appended to
  `<store>/.zkm-state/zkm-scan-skipped.jsonl` with `reason: "below-min-chars"`
  and the threshold it was judged against, so a re-run does not re-OCR it. A
  CHANGED `min_text_chars` invalidates the entry and the file is re-OCR'd.
- `progress(current, total, message)` callback may raise to cancel
  (core's PluginInterrupt); partial results before the raise are kept.

## Testing conventions

- Hermetic: `tmp_path` stores built by `tests/conftest.py:make_store()`; no
  network, no real store, no system OCR in unit tests.
- Mock seams: `zkm_scan.convert.pytesseract.image_to_string`,
  `zkm_scan.convert.pytesseract.image_to_data`,
  `zkm_scan.convert._pdf_to_pil_images`, `zkm_scan.convert.pytesseract.get_languages`.
- Red tests in `tests/test_roadmap.py` are the executable spec for ROADMAP.md
  items (each carries a `# roadmap:XXXX` comment). They are SUPPOSED to fail
  until their item is implemented — do not delete or skip them to get green.

## Versioning

Global bump-and-tag + loose-0.x rule (see core CLAUDE.md / `~/.claude/CLAUDE.md`):
every `pyproject.toml` version change is tagged `vX.Y.Z` in the same commit.
Keep `PLUGIN_VERSION` in `src/zkm_scan/convert.py` and `version:` in BOTH
plugin.yaml copies equal to the pyproject version.

## Relay contract <!-- relay-executor contract v29 -->

This repo is managed by a reviewer/executor relay. Read
`~/.claude/skills/relay/references/executor-contract.md` (in the dotclaude-skills
checkout: `relay/references/executor-contract.md`) before working on any item, then follow
its rules exactly. Do not invoke the relay skill: it injects the orchestrator, not the contract.
