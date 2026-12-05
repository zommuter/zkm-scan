# Roadmap <!-- relay roadmap v1 -->

Executor-facing task spec. Each item is sized for ONE Sonnet session. Items are
the single source of truth — TODO.md carries only a summary line. Executors tick
checkboxes; only the reviewer adds, removes, or re-scopes items.

All implementation goes into `src/zkm_scan/convert.py` (NEVER the root shim).

`uv run pytest` CANNOT work in a relay worktree (the editable `zkm` dep is a
relative path). Every done-check below therefore uses the venv form documented in
CLAUDE.md §`uv run` does NOT work in a relay worktree:

```sh
PYTHONPATH="$PWD/src:$PWD/tests" \
  ~/src/zkm/plugins/zkm-scan/.venv/bin/python -m pytest -q -p no:cacheprovider
```

## Items

## Done (relay-verified)

- id:6913 — zkm-pdf routing contract (text-layer probe + pdf-producer sidecar skip)
- id:8810 — below-threshold skip ledger (no re-OCR on unchanged threshold)
- id:c199 — configurable DPI for PDF rasterization (default 300)
- id:5d7d — OCR confidence in frontmatter (observe-only)
- id:9ed738 — HEIC/HEIF support via optional pillow-heif extra
- id:aae8 — tz-aware EXIF dates + pages field for PDF-sourced docs
- id:5c02 — graceful ValueError for missing tesseract language packs
- id:874c — namespace OCR confidence key `ocr_confidence` → `scan_ocr_confidence`
- id:600c — DST-safe EXIF timezone offset (IANA zone on the photo's own date)
- id:02bd — adopt shared `zkm.pdftext` helper for scanned-only routing (stripped char count + `resolve_threshold`; verified green 2026-06-26)
