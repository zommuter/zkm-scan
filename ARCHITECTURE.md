# zkm-scan architecture

Decisions with rationale and rejected alternatives. Code-level conventions live
in CLAUDE.md; executor tasks in ROADMAP.md.

## Routing contract with zkm-pdf ("scanned-only")

**The decision of what counts as scanned-only is made by text-layer probing,
and today it lives entirely in zkm-pdf.**

- **zkm-pdf** extracts the text layer with pypdf. If extracted chars <
  `min_text_chars` (zkm-pdf default **100**), it emits no md, and logs the file
  to `<store>/.zkm-state/zkm-pdf-skipped.jsonl` — explicitly "intended for
  zkm-scan". So: *text PDF → zkm-pdf; scanned-only PDF → falls through.*
- **zkm-scan** OCRs images and PDFs. Its own `min_text_chars` (default **10**)
  is a different knob with different semantics: a junk-OCR floor ("did tesseract
  read anything"), not a routing decision. The defaults differ on purpose —
  100 chars ≈ "has a real text layer", 10 chars ≈ "OCR found more than noise".

### How zkm-scan reciprocates it

Originally zkm-scan OCR'd **every** owned inbox PDF, including ones with a good
text layer, so a text PDF attached to a mail was ingested twice — pypdf-extracted
under `pdfs/` by zkm-pdf AND OCR'd under `scans/` by zkm-scan (worse text,
duplicate search hits). The two-stage skip that fixed it is the contract now:

1. Skip a PDF whose CAS sidecar already lists a `pdf` producer (zkm-pdf has
   demonstrably claimed it — cheapest, zero-dep signal).
2. Otherwise probe the text layer with pypdf; if extracted chars ≥
   `pdf_text_threshold` (default 100, mirroring zkm-pdf), skip and log to
   `<store>/.zkm-state/zkm-scan-skipped.jsonl` with `reason: "text-layer"`.
   Text PDFs are *left for zkm-pdf even when zkm-pdf is not installed* —
   OCR-as-fallback was rejected because OCR output of a text PDF is strictly
   worse than extraction, and silently producing the worse version would mask
   the missing plugin.

The counting semantics are NOT re-implemented here: `_probe_pdf_text` mirrors
`zkm.pdftext.probe` and the threshold comes from `zkm.pdftext.resolve_threshold`,
so the shared core helper is the single source of truth and a local
`pdf_text_threshold` key stays honoured as an override.

Rejected alternatives:
- *Consume zkm-pdf's skip log as an allowlist* (only OCR what zkm-pdf
  explicitly skipped): breaks single-plugin installs and `source_dir` imports
  that never pass through zkm-pdf.
- *Keep an independent char-counting probe in each plugin*: two definitions of
  "has a text layer" drift, and the drift is invisible (both plugins skip, or
  both claim, the same file).

## Why a plugin of its own (vs OCR inside zkm-pdf)

Different system deps (tesseract + language packs + poppler vs pure-python
pypdf), different cost profile (OCR is seconds/page), and images are in scope
here but meaningless for zkm-pdf. Keeping zkm-pdf dependency-light was the
deciding factor.

## Input model: owned inbox + optional source_dir

- **Path 1 — inbox**: walk `inbox/**` symlinks with scan-able extensions,
  resolve to the CAS object, process only if the sidecar lists a known upstream
  producer (`eml`, `photo`, `scan`). Rationale: the plugin-spec
  no-op-on-unowned rule — foreign plugins stage files in `inbox/` too, and
  claiming them would corrupt their pipelines. Rejected: processing everything
  in `inbox/` (breaks plugin isolation), or an explicit handoff queue (more
  moving parts than sidecar inspection, which already exists).
- **Path 2 — `source_dir`**: external read-only walk → `zkm.cas.write_object`
  under `originals/scans/` → `inbox/scans/` symlink with sidecar producer
  `scan`. The symlink makes Path 2 output indistinguishable from Path 1 input
  (`scan` is in its own upstream set), so re-runs flow through one code path.

## Output model

- One md per document, `scans/YYYY/MM/<date>_<slug>.md`. Per-doc (not per-page)
  because a scanned letter is one retrieval unit; pages are preserved as
  `<!-- page N -->` markers in the body (page numbers keep their original
  index even when blank pages in between produce no text).
- Frontmatter: core required set + `original` (store-relative path to the
  preserved source) + `scan_ocr_chars` + `scan_ocr_confidence`, plus `pages` for
  PDF-sourced docs. The body starts with a relative `[original PDF|image](...)`
  link so the md remains useful standalone.
- Date precedence EXIF `DateTimeOriginal` → mtime: scan date of a photographed
  receipt is closer to the document's real date than the file's copy-time.
  Rejected: OCR-extracted document dates (Phase-2 NER territory, not a
  converter's job).

## Frontmatter key registry posture

Core's `zkm.conformance.validate_frontmatter` carries a **warn-level** rule: a
bare scalar frontmatter key (str/int/float/bool; lists and dicts are exempt) is
conformant only if it is in core's `CORE_OWNED_SCALARS` registry or namespaced
`<plugin>_<key>` — here `scan_`. Warn-level, never fail, so existing stores keep
validating; but a plugin is expected to be clean.

The rule forces a per-key judgment, and the owner's flat-namespacing ruling
(2026-06-13) decides it one of two ways:

- **A key whose meaning is private to this plugin gets the `scan_` prefix.**
  That is why `ocr_confidence` became `scan_ocr_confidence`: nothing outside
  zkm-scan has an opinion on tesseract's mean word confidence.
- **A key whose meaning is UNIFORM across several plugins gets registered
  core-owned instead**, like `sha256` and `subject`. Namespacing such a key per
  plugin would give the same concept four spellings and make a cross-store query
  impossible. `original` (store-relative path to the preserved source artifact,
  emitted by zkm-pdf / zkm-eml / zkm-photo / zkm-scan) is this case.

The cost of the second branch is that it is **cross-repo**: a single plugin
cannot register a key in core, and the emitters must not rename ahead of the
registration or they fragment the key they are trying to unify. So a
uniform-meaning key stays bare and warning here until core registers it, and the
warning is accepted deliberately rather than silenced — see ROADMAP.md /
REVIEW_ME.md for which keys are in that state. Rejected: namespacing a
cross-plugin key as `scan_original` to clear the warning locally (clears the
warning, destroys the shared meaning), and dropping the key (the body link alone
cannot be queried).

## Dedup & idempotency

SHA-256 of source bytes, compared against `sha256:` frontmatter harvested from
`scans/**/*.md` at startup. The md tree itself is the ledger — no extra state
file to drift (DB-pivot rejected store-wide; see core docs). One cost accepted:
the startup scan is O(corpus).

A *skipped* file has no md, so the md tree alone cannot remember it and OCR (the
expensive step) would repeat every run. The second ledger
`<store>/.zkm-state/zkm-scan-skipped.jsonl` carries exactly that memory, one JSON
object per line (`{"path", "sha256", "reason", ...reason-specific fields}`),
deliberately mirroring zkm-pdf's `zkm-pdf-skipped.jsonl` rather than inventing a
format. A `below-min-chars` entry records the `threshold` it was judged against,
so raising or lowering `min_text_chars` invalidates it and the file is re-OCR'd
instead of being silently excluded forever by a decision taken under the old
threshold. Rejected: keying the ledger on path (a moved or re-attached file
re-OCRs; sha256 is the identity the dedup already uses) and keying it on sha
alone without the threshold (an un-invalidatable skip).

## Packaging: src layout + shim (SB5)

`src/zkm_scan/` is the real package (wheel, entry point `scan = "zkm_scan"`);
root `convert.py` is a one-line re-export shim so core's filesystem discovery
(dev workflow: repo dropped under `plugins/`) still finds a loadable
`convert.py`. Rejected: root-module-only (cannot build a clean wheel),
package-only (breaks filesystem discovery for un-installed dev checkouts).
Cost: `plugin.yaml` exists twice (root for filesystem scan, in-package for the
wheel) — guarded by a byte-equality test.

## Config (M2)

Bare snake_case keys (`source_dir`, `lang`, `min_text_chars`) from the `scan:`
section of `zkm-config.yaml`. The pre-M2 `SCAN_*` names survived in the test
suite long after the code migrated — which, combined with the SB5 shim, silently
broke the whole suite (tests imported the shim and patched attributes it does
not have; collection error since). Lesson encoded as tests now; do not let
tests target the shim.

## Testing strategy

Two tiers:
1. **Unit (default)**: tesseract/poppler fully mocked at the
   `zkm_scan.convert.*` seams; hermetic tmp stores. Rationale: OCR output is
   environment-sensitive (tesseract version, language packs) — asserting on it
   in unit tests would be flaky and slow.
2. **Integration** (`tests/test_integration_ocr.py`): real tesseract + poppler,
   auto-skip with a clear marker when binaries are missing. Asserts loose
   substring matches on large-font rendered text, never exact OCR output.
