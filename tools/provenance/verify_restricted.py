"""Check a delivered copy of restricted (tier-2) data against data/restricted/MANIFEST.json and FILES.tsv.gz.

Lay the delivered files out under their logical ids, by default below data/restricted/files/ (ignored by git):
a file unit is the file <root>/<id>, any other unit is the folder <root>/<id>. Units that are not present are
reported and skipped.

  python tools/provenance/verify_restricted.py [ROOT] [--unit ID ...]

For every present unit the script checks the file count, each file's size and SHA-256 against FILES.tsv.gz, and
the unit hash in MANIFEST.json. Loose store blobs are listed in FILES.tsv.gz by a 16-character prefix of their
content address; if the optional zstandard package is installed, each such blob is also checked by hashing its
decompressed content. Exits with status 1 if any present unit fails. Standard library only otherwise.
"""
import argparse
import gzip
import hashlib
import json
import pathlib
import re
import sys
from collections import defaultdict

ROOT = pathlib.Path(__file__).resolve().parents[2]
RESTRICTED = ROOT / "data" / "restricted"
BLOB = re.compile(r"^(.*blobs/)[0-9a-f]{2}/[0-9a-f]{2}/([0-9a-f]{64})\.json\.zst$")

try:
    import zstandard
except ImportError:  # optional
    zstandard = None


def sha256_file(path: pathlib.Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def load_files_list():
    rows = defaultdict(dict)
    with gzip.open(RESTRICTED / "FILES.tsv.gz", "rt", encoding="utf-8") as fh:
        for line in fh:
            if line.startswith("#"):
                continue
            unit, path, size, digest = line.rstrip("\n").split("\t")
            rows[unit][path] = (int(size), digest)
    return rows


def check_unit(unit, expected, base: pathlib.Path):
    """Return a list of problems for one present unit (empty list means it matches)."""
    problems = []
    if unit["unit"] == "file":
        if sha256_file(base) != unit["sha256"]:
            problems.append("file hash differs")
        return problems
    present = {p.relative_to(base).as_posix(): p for p in base.rglob("*") if p.is_file()}
    hashes = []
    matched = set()
    for rel, path in sorted(present.items()):
        digest = sha256_file(path)
        hashes.append(digest)
        size = path.stat().st_size
        if rel in expected:
            matched.add(rel)
            if expected[rel] != (size, digest):
                problems.append(f"{rel}: size or hash differs")
            continue
        blob = BLOB.match(rel)
        key = f"{blob.group(1)}{blob.group(2)[:16]}..." if blob else None
        if key in expected:
            matched.add(key)
            if expected[key][0] != size:
                problems.append(f"{rel}: size differs")
            if zstandard is not None:
                raw = zstandard.ZstdDecompressor().decompress(path.read_bytes(), max_output_size=1 << 31)
                if hashlib.sha256(raw).hexdigest() != blob.group(2):
                    problems.append(f"{rel}: content does not match its name")
        else:
            problems.append(f"{rel}: not in the manifest")
    missing = set(expected) - matched
    if missing:
        problems.append(f"{len(missing)} listed file(s) missing")
    agg = hashlib.sha256(("\n".join(sorted(hashes)) + "\n").encode()).hexdigest()
    if not missing and agg != unit["sha256_of_sorted_file_hashes"]:
        problems.append("unit hash differs")
    return problems


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("root", nargs="?", type=pathlib.Path, default=RESTRICTED / "files")
    ap.add_argument("--unit", action="append", default=[], help="check only these unit ids")
    args = ap.parse_args()

    manifest = json.loads((RESTRICTED / "MANIFEST.json").read_text(encoding="utf-8"))
    files = load_files_list()
    units = [u for u in manifest["units"] if not args.unit or u["id"] in args.unit]
    checked = failed = absent = 0
    for unit in units:
        base = args.root / unit["id"].rstrip("/")
        if not base.exists():
            absent += 1
            continue
        checked += 1
        problems = check_unit(unit, files[unit["id"]], base)
        status = "ok" if not problems else "FAIL"
        failed += bool(problems)
        print(f"{status:4} {unit['id']}")
        for p in problems[:20]:
            print(f"     {p}")
    print(f"\n{checked} unit(s) checked, {failed} failed, {absent} not present")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
