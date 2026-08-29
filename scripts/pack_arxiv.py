#!/usr/bin/env python3
"""Build a minimal arXiv Submission 1.5 zip (pdfLaTeX).

Layout of the zip (compilation root = zip root):
  00README
  main.tex
  figures/*.png  (only files referenced by main.tex)

Does not include PDFs, logs, TeX snapshots, or unused figures.
"""

from __future__ import annotations

import re
import shutil
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PAPER = ROOT / "paper"
DIST = ROOT / "dist" / "arxiv"
ZIP_PATH = ROOT / "dist" / "arxiv_source.zip"

USED_FIGURES = [
    "fig4_roc_curve.png",
    "fig5_pr_curve.png",
    "fig6_confusion_matrix.png",
    "fig7_entropy_histogram.png",
    "fig10_sample_convergence.png",
    "fig_baselines.png",
    "fig_family_anatomy.png",
    "fig_search_pool.png",
]

README00 = """{
  "process": {
    "compiler": "pdflatex"
  },
  "sources": [
    { "filename": "main.tex", "usage": "toplevel" }
  ]
}
"""


def referenced_figures(tex: str) -> set[str]:
    return set(re.findall(r"figures/([A-Za-z0-9_-]+\.(?:png|pdf|jpg|jpeg))", tex))


def main() -> None:
    tex_src = PAPER / "main.tex"
    tex = tex_src.read_text()
    found = referenced_figures(tex)
    expected = set(USED_FIGURES)
    if found != expected:
        print("Figure list mismatch vs main.tex:", file=sys.stderr)
        print("  in tex not in pack:", sorted(found - expected), file=sys.stderr)
        print("  in pack not in tex:", sorted(expected - found), file=sys.stderr)
        sys.exit(1)

    if DIST.exists():
        shutil.rmtree(DIST)
    fig_dir = DIST / "figures"
    fig_dir.mkdir(parents=True)
    shutil.copy2(tex_src, DIST / "main.tex")
    (DIST / "00README").write_text(README00)
    for name in USED_FIGURES:
        src = PAPER / "figures" / name
        if not src.exists():
            print(f"missing figure {src}", file=sys.stderr)
            sys.exit(1)
        shutil.copy2(src, fig_dir / name)

    ZIP_PATH.parent.mkdir(parents=True, exist_ok=True)
    if ZIP_PATH.exists():
        ZIP_PATH.unlink()
    with zipfile.ZipFile(ZIP_PATH, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for path in sorted(DIST.rglob("*")):
            if path.is_file():
                zf.write(path, path.relative_to(DIST).as_posix())

    print(f"wrote {DIST}")
    print(f"wrote {ZIP_PATH} ({ZIP_PATH.stat().st_size} bytes)")
    print("Upload arxiv_source.zip to arXiv; choose pdfLaTeX if asked.")
    print("Do not add main.pdf, extra .tex snapshots, or unused figures.")


if __name__ == "__main__":
    main()
