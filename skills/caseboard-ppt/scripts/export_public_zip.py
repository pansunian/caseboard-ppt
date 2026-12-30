#!/usr/bin/env python3
"""Export a clean, lightweight, MIT-safe public ZIP of caseboard-ppt.

Excludes local-references/ (private commercial references), references/_legacy/,
and legacy fictional boards (assets/boards/), while injecting a BYOR README stub
so recipients can optionally plug in their own local reference images or PDFs.
"""
import argparse
import re
import zipfile
from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parent.parent

BYOR_README = """# Local References (BYOR — Bring Your Own References)

This public package does **not** bundle third-party commercial Caseboard PDFs or
copyrighted images. Out of the box, the skill works using its original built-in
`assets/do-dont-atlas.png` visual guide plus the project's own brand assets.

## How to plug in your own reference library (optional)

1. Add authorized reference images or PDFs to this folder, or attach them
   to your request. Skip this step to design from project assets alone.
2. Optionally create `index.md` here to record your personal layout preferences
   and explicitly rejected patterns.
3. When authorized for this task, the skill will inspect the chosen
   full-resolution reference page (not just a summary) to borrow spatial
   relationships without copying third-party brands, copy, or metrics.

> Keep commercial reference collections local; do not commit them to public repos.
"""

EXCLUDE_TOP = {"local-references", ".git", "__pycache__", ".DS_Store"}
EXCLUDE_SUB = {
    Path("references/_legacy"),
    Path("assets/boards"),
}


def detect_version(skill_md: Path) -> str:
    m = re.search(r'version:\s*"([^"]+)"', skill_md.read_text(encoding="utf-8"))
    return m.group(1) if m else "dev"


def should_include(rel: Path) -> bool:
    if any(part in EXCLUDE_TOP or part.startswith(".") for part in rel.parts):
        return False
    for ex in EXCLUDE_SUB:
        if rel == ex or ex in rel.parents:
            return False
    if rel.suffix in {".pyc", ".zip"}:
        return False
    return True


def write_member(archive: zipfile.ZipFile, name: str, data: bytes) -> None:
    info = zipfile.ZipInfo("caseboard-ppt/" + name, date_time=(2026, 1, 1, 0, 0, 0))
    info.external_attr = 0o100644 << 16
    archive.writestr(info, data, compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)


def export_zip(out_path: Path, root: Path = SKILL_ROOT) -> tuple[int, int]:
    files_added = 0
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(out_path, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
        for p in sorted(root.rglob("*")):
            rel = p.relative_to(root)
            if not should_include(rel):
                continue
            if p.is_symlink():
                raise ValueError(f"Symlink is not distributable: {rel}")
            if not p.is_file():
                continue
            if p.name != "LICENSE" and p.suffix not in {".md", ".yaml", ".txt", ".py", ".svg", ".png", ".json"}:
                raise ValueError(f"Unexpected release file: {rel}")
            write_member(zf, rel.as_posix(), p.read_bytes())
            files_added += 1
        write_member(zf, "local-references/README.md", BYOR_README.encode("utf-8"))
        files_added += 1
    return files_added, out_path.stat().st_size


def main():
    ver = detect_version(SKILL_ROOT / "SKILL.md")
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument(
        "-o", "--output", type=Path,
        default=Path.cwd() / f"caseboard-ppt-v{ver}-public.zip",
        help="Destination public zip path",
    )
    args = ap.parse_args()
    count, size = export_zip(args.output.resolve())
    print(f"Exported {count} files ({size / 1024:.1f} KB) -> {args.output.resolve()}")


if __name__ == "__main__":
    main()
