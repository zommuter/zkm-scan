"""Executable spec for ROADMAP.md items — each test carries a `# roadmap:XXXX`
comment mapping it to its item.

These tests are SUPPOSED to be RED until their item is implemented; do not
delete, skip, or weaken them to get a green suite. Two tests are green-by-design
guards and are marked as such (they pin behavior that must NOT change while the
item is implemented).
"""

from __future__ import annotations

import sys
from pathlib import Path
from unittest.mock import patch

import frontmatter
import pytest
from PIL import Image

from conftest import (
    cfg,
    make_inbox_item,
    make_jpeg,
    make_store,
    make_text_pdf,
    read_skip_log,
)
from zkm_scan.convert import convert

OCR = "zkm_scan.convert.pytesseract.image_to_string"
OCR_DATA = "zkm_scan.convert.pytesseract.image_to_data"
GET_LANGS = "zkm_scan.convert.pytesseract.get_languages"
PDF2IMG = "zkm_scan.convert._pdf_to_pil_images"

LONG_TEXT = "This is a regular text PDF with a real extractable text layer. " * 4


@pytest.fixture
def store(tmp_path: Path) -> Path:
    return make_store(tmp_path)


@pytest.fixture
def src(tmp_path: Path) -> Path:
    d = tmp_path / "scan_src"
    d.mkdir()
    return d


# ═══ id:6913 — honor the zkm-pdf routing contract ═════════════════════════════

def test_6913_pdf_producer_sidecar_skipped(store):  # roadmap:6913
    """Inbox PDF already claimed by zkm-pdf (sidecar `pdf` producer) → no OCR md."""
    sha = "ab" * 32
    make_inbox_item(
        store,
        "letter.pdf",
        producers=[
            {"plugin": "eml", "message": "mail/msg.md", "sha256": sha},
            {"plugin": "pdf", "message": "pdfs/2026/06/letter.md", "sha256": sha},
        ],
        content=b"%PDF-1.4 fake scanned payload",
    )
    with (
        patch(PDF2IMG, return_value=[Image.new("RGB", (64, 64))]),
        patch(OCR, return_value="OCR text that is long enough to pass the floor"),
    ):
        created = convert(store, cfg())
    assert created == []


def test_6913_text_layer_pdf_skipped_and_logged(store, src):  # roadmap:6913
    """source_dir PDF with a real text layer (≥ pdf_text_threshold chars) is
    left for zkm-pdf: no md, no CAS object, one skip-log entry reason=text-layer."""
    make_text_pdf(src / "report.pdf", LONG_TEXT)
    with (
        patch(PDF2IMG, return_value=[Image.new("RGB", (64, 64))]),
        patch(OCR, return_value="OCR text that is long enough to pass the floor"),
    ):
        created = convert(store, cfg(src))
    assert created == []
    # skips leave no traces in the store (mirrors zkm-pdf's probe-before-write)
    cas_files = [
        f for f in (store / "originals" / "scans" / "_objects").rglob("*")
        if f.is_file() and not f.name.endswith(".json")
    ]
    assert cas_files == []
    entries = [e for e in read_skip_log(store) if e.get("reason") == "text-layer"]
    assert len(entries) == 1
    assert entries[0]["text_chars"] >= 100
    assert entries[0]["sha256"]


def test_6913_scanned_pdf_still_processed(store, src):  # roadmap:6913
    """GUARD (green by design): a PDF without an extractable text layer must
    keep being OCR'd — do not over-skip while implementing the probe."""
    (src / "scan.pdf").write_bytes(b"%PDF-1.4 fake scanned payload, no text layer")
    with (
        patch(PDF2IMG, return_value=[Image.new("RGB", (64, 64))]),
        patch(OCR, return_value="Scanned page text from tesseract"),
    ):
        created = convert(store, cfg(src))
    assert len(created) == 1


# ═══ id:8810 — below-threshold skip ledger (no re-OCR) ════════════════════════

def test_8810_below_threshold_not_reocred(store, src):  # roadmap:8810
    """Second run with unchanged threshold must not re-OCR a known-blank file."""
    make_jpeg(src / "blank.jpg")
    with patch(OCR, return_value="") as first_ocr:
        assert convert(store, cfg(src)) == []
    assert first_ocr.called  # first run did the (expensive) OCR

    with patch(OCR, return_value="") as second_ocr:
        assert convert(store, cfg(src)) == []
    assert not second_ocr.called  # ledger hit — no re-OCR


def test_8810_skip_logged_with_reason(store, src):  # roadmap:8810
    make_jpeg(src / "blank.jpg")
    with patch(OCR, return_value="x"):  # 1 char < min_text_chars=10
        convert(store, cfg(src))
    entries = [e for e in read_skip_log(store) if e.get("reason") == "below-min-chars"]
    assert len(entries) == 1
    assert entries[0]["ocr_chars"] == 1
    assert entries[0]["threshold"] == 10
    assert entries[0]["sha256"]


# ═══ id:5c02 — graceful missing-language-pack error ═══════════════════════════

def test_5c02_missing_language_pack_clear_error(store, src):  # roadmap:5c02
    """Configured lang pack not installed → ValueError naming the missing pack."""
    make_jpeg(src / "doc.jpg")
    with (
        patch(GET_LANGS, return_value=["eng", "osd"]),
        patch(OCR, return_value="text that would otherwise be emitted"),
    ):
        with pytest.raises(ValueError, match="deu"):
            convert(store, cfg(src, lang="deu+eng"))


def test_5c02_get_languages_unavailable_falls_through(store, src):  # roadmap:5c02
    """GUARD (green by design): if get_languages itself fails (tesseract absent
    or too old), the pre-check is skipped — never a new failure mode."""
    make_jpeg(src / "doc.jpg")
    with (
        patch(GET_LANGS, side_effect=RuntimeError("tesseract not found")),
        patch(OCR, return_value="text long enough to emit"),
    ):
        created = convert(store, cfg(src, lang="deu+eng"))
    assert len(created) == 1


# ═══ id:c199 — configurable DPI for PDF rasterization ═════════════════════════

def test_c199_default_dpi_300(store, src):  # roadmap:c199
    (src / "scan.pdf").write_bytes(b"%PDF-1.4 fake scanned payload")
    with (
        patch(PDF2IMG, return_value=[Image.new("RGB", (64, 64))]) as p2i,
        patch(OCR, return_value="Scanned page text from tesseract"),
    ):
        convert(store, cfg(src))
    assert p2i.called
    assert p2i.call_args.kwargs.get("dpi") == 300


def test_c199_configured_dpi_forwarded(store, src):  # roadmap:c199
    (src / "scan.pdf").write_bytes(b"%PDF-1.4 fake scanned payload")
    with (
        patch(PDF2IMG, return_value=[Image.new("RGB", (64, 64))]) as p2i,
        patch(OCR, return_value="Scanned page text from tesseract"),
    ):
        convert(store, cfg(src, dpi="150"))
    assert p2i.called
    assert p2i.call_args.kwargs.get("dpi") == 150


# ═══ id:5d7d — OCR confidence in frontmatter (observe-only) ═══════════════════

def test_5d7d_ocr_confidence_in_frontmatter(store, src):  # roadmap:5d7d
    """ocr_confidence = mean of word confidences ≥ 0, rounded to 1 decimal."""
    make_jpeg(src / "receipt.jpg")
    data = {
        # pytesseract dict output: conf as strings, -1 for non-word boxes
        "conf": ["90", "80", "-1", "70"],
        "text": ["Invoice", "total", "", "42"],
    }
    with (
        patch(OCR, return_value="Invoice total 42 EUR"),
        patch(OCR_DATA, return_value=data),
    ):
        created = convert(store, cfg(src))
    assert len(created) == 1
    post = frontmatter.load(created[0])
    assert post.metadata["scan_ocr_confidence"] == 80.0  # (90+80+70)/3  id:874c rename


# ═══ id:9ed738 — HEIC/HEIF support via optional pillow-heif ═════════════════════

def test_9ed738_heic_without_pillow_heif_logs_notice(store, src, monkeypatch):  # roadmap:9ed738
    """pillow-heif unavailable → .heic candidates logged, not silently invisible."""
    monkeypatch.setitem(sys.modules, "pillow_heif", None)  # forces ImportError
    (src / "photo.heic").write_bytes(b"\x00\x00\x00\x18ftypheic fake")
    with patch(OCR, return_value="text long enough to emit"):
        created = convert(store, cfg(src))
    assert created == []
    entries = [e for e in read_skip_log(store) if e.get("reason") == "heic-unsupported"]
    assert len(entries) == 1
    assert entries[0]["path"].endswith("photo.heic")


def test_9ed738_heic_processed_when_supported(store, src):  # roadmap:9ed738
    """With pillow-heif installed, .heic files are OCR'd like any image."""
    pillow_heif = pytest.importorskip("pillow_heif")
    pillow_heif.register_heif_opener()
    img = Image.new("RGB", (64, 64), color=(120, 130, 140))
    img.save(src / "photo.heic", format="HEIF")
    with patch(OCR, return_value="text long enough to emit"):
        created = convert(store, cfg(src))
    assert len(created) == 1


# ═══ id:aae8 — frontmatter conformance: tz-aware EXIF date + pages ════════════

def test_aae8_exif_date_is_tz_aware_and_conformant(store, src):  # roadmap:aae8
    """EXIF-dated docs must carry a tz-aware date and pass core conformance."""
    from zkm.conformance import validate_frontmatter

    img = Image.new("RGB", (64, 64), color=(50, 60, 70))
    exif = Image.Exif()
    exif[36867] = "2024:03:05 14:30:00"  # DateTimeOriginal
    img.save(src / "photo.jpg", format="JPEG", exif=exif)

    with patch(OCR, return_value="Receipt text from a photographed document"):
        created = convert(store, cfg(src))
    assert len(created) == 1
    post = frontmatter.load(created[0])
    date_str = str(post.metadata["date"])
    assert date_str.startswith("2024-03-05T14:30:00")  # EXIF date was used
    findings = validate_frontmatter(dict(post.metadata), "scan")
    # The ONE tolerated residue is `original`: a cross-plugin scalar with uniform
    # meaning across zkm-pdf/eml/photo/scan, which the owner's field doctrine
    # registers CORE-OWNED rather than namespacing per plugin (closed id:df3e,
    # folded into zkm-calendar id:f421). No zkm-scan commit can clear it, so
    # asserting `findings == []` here would leave every frontmatter item in this
    # repo un-closeable. See ARCHITECTURE.md §Frontmatter key registry posture.
    #
    # Deliberately fails in BOTH directions: red if zkm-scan regresses (a new
    # bare key, a tz-less date), and red once core registers `original` -- at
    # which point tighten it back to `findings == []`.
    assert [f.message for f in findings] == [
        "unregistered bare scalar key 'original' (not core-owned, not "
        "'scan_'-prefixed)"
    ]


def test_aae8_pdf_frontmatter_has_pages(store, src):  # roadmap:aae8
    """PDF-sourced mds carry pages: <total page count> (parity with zkm-pdf)."""
    (src / "scan.pdf").write_bytes(b"%PDF-1.4 fake scanned payload")
    page_imgs = [Image.new("RGB", (64, 64)), Image.new("RGB", (64, 64))]
    with (
        patch(PDF2IMG, return_value=page_imgs),
        patch(OCR, side_effect=["Page one text", "Page two text"]),
    ):
        created = convert(store, cfg(src))
    assert len(created) == 1
    post = frontmatter.load(created[0])
    assert post.metadata["pages"] == 2


# ═══ id:1686 — namespace the `ocr_chars` FRONTMATTER key (not the skip log) ═══
#
# RED spec authored by handoff 2026-10-23. The rename is frontmatter-only; the
# identically-named skip-log JSON field must NOT move. Four assertions across
# three code paths, so special-casing one of them is harder than doing the real
# rename (id:108e triangulation).

def test_1686_frontmatter_key_is_namespaced(store, src):  # roadmap:1686
    """Image-sourced md frontmatter carries scan_ocr_chars, never bare ocr_chars."""
    make_jpeg(src / "letter.jpg")
    text = "A scanned letter with a known, odd character count."
    with patch(OCR, return_value=text):
        created = convert(store, cfg(src))
    assert len(created) == 1
    meta = frontmatter.load(created[0]).metadata

    assert "ocr_chars" not in meta, (
        "bare `ocr_chars` is unregistered under the core conformance rule "
        "(id:e2c4); it must be emitted as `scan_ocr_chars`"
    )
    assert meta["scan_ocr_chars"] == len(text)


def test_1686_namespaced_key_tracks_the_real_length(store, src):  # roadmap:1686
    """A second, longer document: the value is len(text), not a constant."""
    make_jpeg(src / "long.jpg")
    # 739 chars, deliberately not the other test's length. NO trailing whitespace,
    # on purpose: `_ocr_image` returns `image_to_string(...).strip()`, so a fixture
    # ending in a space makes the exact-equality assertion below unsatisfiable by
    # any correct implementation. The handoff's original `"Line of OCR output. " * 37`
    # asserted 740 against a stripped 739 and was handed back as un-doable (run
    # relay-20261023-150149-13504); fixture corrected by review 2026-10-24, with the
    # assertion logic deliberately left unchanged.
    text = " ".join(["Line of OCR output."] * 37)
    with patch(OCR, return_value=text):
        created = convert(store, cfg(src))
    meta = frontmatter.load(created[0]).metadata
    assert meta["scan_ocr_chars"] == len(text)
    other = "A scanned letter with a known, odd character count."
    assert meta["scan_ocr_chars"] != len(other)


def test_1686_pdf_path_is_namespaced_too(store, src):  # roadmap:1686
    """The PDF code path emits the same namespaced key (it builds its own text)."""
    (src / "scan.pdf").write_bytes(b"%PDF-1.4 fake scanned payload")
    page_imgs = [Image.new("RGB", (64, 64)), Image.new("RGB", (64, 64))]
    with (
        patch(PDF2IMG, return_value=page_imgs),
        patch(OCR, side_effect=["Page one text", "Page two text"]),
    ):
        created = convert(store, cfg(src))
    meta = frontmatter.load(created[0]).metadata
    assert "ocr_chars" not in meta
    assert meta["scan_ocr_chars"] > 0


# regression-guard (passes today): roadmap:1686
def test_1686_skip_log_field_is_NOT_renamed(store, src):  # roadmap:1686
    """The `.zkm-state` skip-log keeps `ocr_chars` — the rename is frontmatter-only.

    Guards the blanket find-and-replace failure mode: the skip ledger is a
    private JSON state file, the core frontmatter conformance rule does not
    reach it, and renaming the field there silently invalidates every existing
    `below-min-chars` entry (they would stop matching and get re-OCR'd).
    """
    make_jpeg(src / "blank.jpg")
    with patch(OCR, return_value="x"):  # 1 char < min_text_chars=10
        convert(store, cfg(src))
    entries = [e for e in read_skip_log(store) if e.get("reason") == "below-min-chars"]
    assert len(entries) == 1
    assert entries[0]["ocr_chars"] == 1
    assert "scan_ocr_chars" not in entries[0]


def test_1686_no_conformance_finding_mentions_ocr_chars(store, src):  # roadmap:1686
    """Core's frontmatter check no longer reports `ocr_chars` for a scan md."""
    from zkm.conformance import validate_frontmatter

    make_jpeg(src / "receipt.jpg")
    with patch(OCR, return_value="Receipt text long enough to emit an md"):
        created = convert(store, cfg(src))
    meta = dict(frontmatter.load(created[0]).metadata)
    offenders = [f.message for f in validate_frontmatter(meta, "scan") if "ocr_chars" in f.message]
    assert offenders == []


# ═══ id:600c — DST-safe EXIF timezone offset (IANA zone, photo's own date) ════

def test_aae8_600c_dst_safe_exif_offset_jan_and_jul(monkeypatch):  # roadmap:aae8
    """Jan EXIF date → winter offset; Jul EXIF date → summer offset (DST-safe).

    Pins the DST-correct behaviour: a named IANA zone applied to the photo's
    own naive date must yield +01:00 in January and +02:00 in July for
    Europe/Zurich.  If the local zone is not Europe/Zurich the test is skipped.
    """
    from zoneinfo import ZoneInfo
    from zkm_scan.convert import _exif_str_to_iso, _LOCAL_ZONE

    if _LOCAL_ZONE is None or str(_LOCAL_ZONE) != "Europe/Zurich":
        pytest.skip("Local zone is not Europe/Zurich — DST assertion only meaningful on owner's machine")

    jan = _exif_str_to_iso("2024:01:15 14:30:00")
    jul = _exif_str_to_iso("2024:07:15 14:30:00")

    assert jan is not None and jan.endswith("+01:00"), f"Expected +01:00 for Jan, got {jan!r}"
    assert jul is not None and jul.endswith("+02:00"), f"Expected +02:00 for Jul, got {jul!r}"


# ═══ id:02bd — switch zkm-scan to the shared zkm.pdftext helper ═══════════════

def test_02bd_scan_routing_agrees_with_shared_pdftext(tmp_path):  # roadmap:02bd
    """zkm-scan's text-layer routing must match the shared zkm.pdftext oracle.

    The cross-plugin drift this item closes is concrete: zkm-scan's local
    `_probe_pdf_text` counts `len(page.extract_text() or "")` (NO `.strip()`),
    while the shared `zkm.pdftext.probe` counts `len(text.strip())`. For a
    whitespace-padded PDF the two char-counts straddle the threshold, so the two
    plugins return DIFFERENT scanned-only verdicts for the SAME PDF — a PDF that
    gets processed by neither (or both). RED until zkm-scan derives its routing
    from `zkm.pdftext` (same probe semantics + the shared `pdf_text_threshold`
    via `resolve_threshold`).
    """
    import pypdf

    from zkm_scan.convert import _probe_pdf_text
    from zkm.pdftext import probe, is_scanned_only, resolve_threshold

    # A page whose visible text is short (≈40 stripped chars) but is heavily
    # whitespace-padded so the unstripped count exceeds the threshold.
    visible = "scanned receipt header only"
    pdf = make_text_pdf(tmp_path / "padded.pdf", visible + (" " * 200))

    reader = pypdf.PdfReader(str(pdf))
    oracle_probe = probe(reader)
    threshold = resolve_threshold({"pdf_text_threshold": 100})

    # Oracle: stripped count is small → scanned-only (must be OCR'd by zkm-scan).
    oracle_scanned_only = is_scanned_only(oracle_probe, threshold)

    # zkm-scan's own verdict for the same PDF + same threshold.
    scan_chars = _probe_pdf_text(pdf)
    assert scan_chars is not None, "probe should not fail on a valid PDF"
    scan_scanned_only = scan_chars < threshold

    assert scan_scanned_only == oracle_scanned_only, (
        "zkm-scan and zkm.pdftext disagree on the scanned-only verdict for the "
        f"same PDF+threshold (scan_chars={scan_chars}, "
        f"oracle_stripped={oracle_probe.total_chars}, threshold={threshold}) — "
        "adopt zkm.pdftext to close the drift."
    )


# == id:2e8ccb -- re-mint the colliding item token (inbound routed:2a77) =======
#
# These three tests are the executable spec for ROADMAP.md's id:2e8ccb, one per
# acceptance clause group. They inspect the repository's own text, not the
# plugin's behaviour, because the item IS a repo-hygiene rename.
#
# The old token is assembled from fragments at import time on purpose: a spec
# that asserts a literal occurs nowhere must not itself be an occurrence, and
# building it at runtime is cheaper and more honest than exempting this file
# (an exemption keyed on a path is exactly what id:856b warns against).

_OLD_TOKEN = "f7" + "d3"
_NEW_TOKEN = "9ed738"
_ITEM = "2e8ccb"

_REPO_ROOT = Path(__file__).resolve().parent.parent

# Scanned file types: everywhere a token can act as an identifier.
_SCANNED_SUFFIXES = {".md", ".py", ".yaml", ".yml", ".feature"}

# The only exemptions, both stable across the archive boundary:
#   - append-only records of what past sessions did; rewriting one falsifies it,
#     and the inbound routed:2a77 forbids it outright;
#   - this item's own per-id detail note, exempt by its id-keyed basename.
_APPEND_ONLY = {"RELAY_LOG.md", "CHANGELOG.md"}
_DETAIL_NOTE = f"docs/ledger-notes/{_ITEM}.md"


def _tracked_text_files() -> list[str]:
    """Repo-relative paths of tracked files whose text can carry a token."""
    import subprocess

    out = subprocess.run(
        ["git", "ls-files", "-z"],
        cwd=_REPO_ROOT,
        capture_output=True,
        text=True,
        check=True,
    ).stdout
    paths = [p for p in out.split("\0") if p]
    assert paths, "git ls-files returned nothing; the scan would pass vacuously"
    return [p for p in paths if Path(p).suffix in _SCANNED_SUFFIXES]


def _read(rel: str) -> str:
    return (_REPO_ROOT / rel).read_text(encoding="utf-8")


def _ledger_block(text: str, token: str) -> list[str]:
    """Lines of the ledger item owning `<!-- id:token -->`.

    The owning line plus the indented continuation lines under it, stopping at
    the next top-level item or a blank line. Keyed on the id, never on the
    file, so it keeps working after `archive-closed.sh` moves the item.
    """
    lines = text.splitlines()
    marker = f"<!-- id:{token} -->"
    starts = [i for i, line in enumerate(lines) if marker in line]
    assert len(starts) == 1, f"expected exactly one {marker} block, found {len(starts)}"
    i = starts[0]
    block = [lines[i]]
    for line in lines[i + 1 :]:
        if not line.strip() or not line[:1].isspace():
            break
        block.append(line)
    return block


def test_2e8ccb_old_token_remints_to_new_token():  # roadmap:2e8ccb
    """Clauses 1-4: the new token appears in each place the old one identified.

    Asserted per location so a partial rename fails on the location it missed,
    and so deleting an occurrence (instead of renaming it) cannot pass.
    """
    import re

    # Clause 1 -- ROADMAP.md's Done line for the HEIC/HEIF item.
    roadmap = _read("ROADMAP.md")
    done_lines = [
        line
        for line in roadmap.splitlines()
        if re.match(rf"-\s+id:{_NEW_TOKEN}\b", line) and "HEIC" in line
    ]
    assert done_lines, (
        f"ROADMAP.md has no `- id:{_NEW_TOKEN}` HEIC/HEIF line in "
        "## Done (relay-verified)"
    )

    # Clause 2 -- the archived item line and its Tests / Done-check sub-bullets.
    block = _ledger_block(_read("ROADMAP.archive.md"), _NEW_TOKEN)
    assert re.match(r"-\s+\[x\]", block[0].strip()), (
        f"the id:{_NEW_TOKEN} item in ROADMAP.archive.md must stay a closed "
        f"`- [x]` item; got: {block[0]!r}"
    )
    assert "HEIC" in block[0], f"wrong archived item renamed: {block[0]!r}"
    body = "\n".join(block)
    assert f"test_{_NEW_TOKEN}_heic_without_pillow_heif_logs_notice" in body, (
        "the archived item's **Tests** sub-bullet still names the old test"
    )
    assert f"-k {_NEW_TOKEN}" in body, (
        "the archived item's **Done-check** `-k` selector still selects the old token"
    )

    # Clause 3 -- the spec file's banner, both def names, both roadmap comments.
    spec = _read("tests/test_roadmap.py")
    assert f"id:{_NEW_TOKEN}" in spec, "the HEIC/HEIF section banner was not renamed"
    for name in (
        f"test_{_NEW_TOKEN}_heic_without_pillow_heif_logs_notice",
        f"test_{_NEW_TOKEN}_heic_processed_when_supported",
    ):
        assert re.search(rf"^def {re.escape(name)}\(", spec, re.MULTILINE), (
            f"tests/test_roadmap.py defines no {name}"
        )
    roadmap_comments = re.findall(rf"#\s*roadmap:{_NEW_TOKEN}\b", spec)
    assert len(roadmap_comments) == 2, (
        f"both HEIC/HEIF tests must carry a `# roadmap:{_NEW_TOKEN}` comment "
        f"(found {len(roadmap_comments)})"
    )

    # Clause 4 -- the pillow-heif fallback comment in the implementation.
    impl = _read("src/zkm_scan/convert.py")
    id_comments = [
        line for line in impl.splitlines() if re.search(rf"#\s*id:{_NEW_TOKEN}\b", line)
    ]
    assert id_comments, (
        f"src/zkm_scan/convert.py carries no `# id:{_NEW_TOKEN}` comment on the "
        "pillow-heif fallback branch"
    )


def test_2e8ccb_surviving_old_token_mentions_are_provenance():  # roadmap:2e8ccb
    """Clause 5: any old-token line left in the tree says so as provenance.

    Stated as a property of the LINE (it must also say "formerly") rather than
    as a list of allowed files, so it survives the item moving from ROADMAP.md
    into ROADMAP.archive.md (id:856b). Only the append-only logs and this
    item's own detail note are exempt, and neither relocates.
    """
    offenders: list[str] = []
    scanned = 0
    for rel in _tracked_text_files():
        if rel in _APPEND_ONLY or rel == _DETAIL_NOTE:
            continue
        scanned += 1
        for lineno, line in enumerate(_read(rel).splitlines(), start=1):
            if _OLD_TOKEN in line and "formerly" not in line.lower():
                offenders.append(f"{rel}:{lineno}: {line.strip()}")
    assert scanned > 5, f"only {scanned} files scanned; the check is vacuous"
    assert not offenders, (
        "live (non-provenance) references to the re-minted token remain; rename "
        "each to the new token, or reword it as explicit `formerly` provenance:\n"
        + "\n".join(offenders)
    )


def test_2e8ccb_renamed_heic_tests_are_collected():  # roadmap:2e8ccb
    """Clause 6: the renamed HEIC/HEIF tests exist and the old names are gone.

    Whole-word `def` matches on the spec file, not loose substring greps, and
    the absence half is asserted on definitions only so a `formerly`-worded
    comment elsewhere in the file cannot fail it.
    """
    import re

    spec = _read("tests/test_roadmap.py")
    stale = re.findall(rf"^def (test_{_OLD_TOKEN}_\w+)\(", spec, re.MULTILINE)
    assert not stale, f"test functions still named after the old token: {stale}"
    new = re.findall(rf"^def (test_{_NEW_TOKEN}_\w+)\(", spec, re.MULTILINE)
    assert len(new) == 2, (
        f"expected the two HEIC/HEIF tests renamed to test_{_NEW_TOKEN}_*, found {new}"
    )
