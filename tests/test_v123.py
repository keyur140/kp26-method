# KP26 Method: the shared blueprint of KP26 Research Lab, with the kp26kit reference toolkit
# Author: KEYUR SHAILESHKUMAR PATEL
# ORCID: https://orcid.org/0009-0008-5261-043X
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; (2) Independent researcher
# Conducted independently; not an official Brunel University London project.
# SPDX-License-Identifier: AGPL-3.0-only
"""Tests for the documents 1.2.3 added: the Ganatri document and the outside-rerun page. No network."""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BOOKS = ROOT / "src" / "kp26kit" / "wizard" / "knowledge" / "books"


def squash(text: str) -> str:
    text = text.replace("\u2019", "'").replace("\u2018", "'").replace("\u201c", '"').replace("\u201d", '"')
    return re.sub(r"\s+", " ", text)


def test_every_quotation_in_the_ganatri_document_is_in_the_authors_books():
    doc = (ROOT / "docs" / "GANATRI.md").read_text(encoding="utf-8")
    section = doc[doc.index("## 3. The author's account"):doc.index("## 4. What the history")]
    books = squash("".join((BOOKS / n).read_text(encoding="utf-8")
                           for n in ("wisdom-for-living-true.md", "sanatana-dharma.md")))
    quotes = re.findall(r"(?m)^> (.+)$", section)
    assert len(quotes) == 14
    for q in quotes:
        assert squash(q) in books, q[:70]


def test_the_ganatri_document_states_its_limits_and_numbers_its_references():
    doc = (ROOT / "docs" / "GANATRI.md").read_text(encoding="utf-8")
    assert "A tradition is not evidence that a method works." in doc
    assert "It is not a claim of descent." in doc and "It is not a claim of rank." in doc
    refs = re.findall(r"(?m)^(\d+)\. ", doc[doc.index("## 9. References"):])
    assert refs == [str(n) for n in range(1, 20)]
    cited = {int(n) for group in re.findall(r"\[(\d+(?:, \d+)*)\]", doc) for n in group.split(", ")}
    assert cited == set(range(1, 20))


def test_the_outside_rerun_page_names_real_files_and_the_printed_results():
    page = (ROOT / "docs" / "OUTSIDE_RERUN.md").read_text(encoding="utf-8")
    for script in re.findall(r"python (examples/\S+\.py)", page):
        assert (ROOT / script).is_file(), script
    evaluation = (ROOT / "examples" / "hello-kp26-world" / "evaluation" / "EVALUATION.md").read_text(encoding="utf-8")
    assert "34 controlled attacks: 28 detected, 6 missed by the check that was asked" in page
    assert "34 controlled attacks: 28 detected, 6 missed by the check that was asked" in evaluation
    assert "492 heads in 1,000 flips (49.2%): as expected." in page
    from kp26kit import __version__
    assert f"--branch v{__version__.split('+')[0]} " in page          # "+fixes" marks main after a release
