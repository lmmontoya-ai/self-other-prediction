"""Check the registration copies in preregistration/ against preregistration/INDEX.json.

Without options, recomputes the SHA-256 of every public copy and prints one row per copy.

For an unredacted copy the index gives the SHA-256, git blob id and length of the original (equal to the copy). For a
redacted copy it gives only a keyed commitment, original_hmac_sha256 = HMAC-SHA256(key, original bytes), so that the
hidden text cannot be confirmed by guessing it. The author keeps the key private and can give it, with the originals,
to an auditor.

  --originals DIR   also check original files given to you later. DIR must hold files under the same relative
                    names as the copies (for example office-m4-config/report_cfe83ec.json). Unredacted originals are
                    compared with the SHA-256 in the index; redacted originals need --key.
  --repo PATH       also check against a clone of the private study repository: the original bytes
                    (git show <commit>:<path>), the git blob id (unredacted copies) and the commit date of every copy.
  --key FILE        the commitment key, as 64 hex characters in a text file. Needed to check redacted originals with
                    --originals or --repo; without it they are reported as not checked.

Exits with status 1 if any check fails. Standard library only.
"""
import argparse
import hashlib
import hmac
import json
import pathlib
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
PREREG = ROOT / "preregistration"


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def git(repo, *args, binary=False):
    out = subprocess.run(["git", "-C", str(repo), *args], capture_output=True, check=True).stdout
    return out if binary else out.decode().strip()


def read_key(path: pathlib.Path) -> bytes:
    text = path.read_text(encoding="ascii").strip()
    try:
        key = bytes.fromhex(text)
    except ValueError:
        key = b""
    if len(key) != 32:
        raise SystemExit(f"{path}: expected a 256-bit key as 64 hex characters")
    return key


def original_ok(copy, data: bytes, key):
    """True or False when the original can be checked, None for a redacted copy without a key."""
    if copy["redacted"]:
        if key is None:
            return None
        return hmac.compare_digest(hmac.new(key, data, hashlib.sha256).hexdigest(), copy["original_hmac_sha256"])
    return sha256(data) == copy["original_sha256"] and len(data) == copy["original_bytes"]


def mark(ok) -> str:
    return "not checked (needs --key)" if ok is None else ("ok" if ok else "FAIL")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--originals", type=pathlib.Path)
    ap.add_argument("--repo", type=pathlib.Path)
    ap.add_argument("--key", type=pathlib.Path)
    args = ap.parse_args()
    key = read_key(args.key) if args.key else None

    index = json.loads((PREREG / "INDEX.json").read_text(encoding="utf-8"))
    failures = 0
    unchecked = 0
    header = (f"{'document':42} {'version':26} {'commit':8} {'commit date (UTC)':20} {'public':7} {'redacted':8} "
              "original (sha256, or hmac-sha256 if redacted)")
    print(header)
    print("-" * len(header))
    for doc in index["documents"]:
        for copy in doc["copies"]:
            path = PREREG / copy["file"]
            ok = path.is_file() and sha256(path.read_bytes()) == copy["public_sha256"]
            if not copy["redacted"] and copy["public_sha256"] != copy["original_sha256"]:
                # Only the untracked CRLF originals differ from their LF copies; the note says so.
                ok = ok and "line endings" in copy.get("note", "")
            failures += not ok
            commit = copy["copy_commit"]
            when = commit["date_utc"] if commit else "untracked"
            committed = ("hmac:" + copy["original_hmac_sha256"]) if copy["redacted"] else copy["original_sha256"]
            print(f"{doc['id']:42} {copy['version']:26} {(commit['short'] if commit else '-'):8} {when:20} "
                  f"{'ok' if ok else 'FAIL':7} {('yes' if copy['redacted'] else 'no'):8} {committed}")
            if args.originals:
                given = args.originals / copy["file"]
                if given.is_file():
                    good = original_ok(copy, given.read_bytes(), key)
                    unchecked += good is None
                    failures += good is False
                    print(f"    original given: {mark(good)}")
            if args.repo:
                if commit:
                    data = git(args.repo, "show", f"{commit['hash']}:{copy['original_path_at_commit']}", binary=True)
                    date = git(args.repo, "show", "-s", "--format=%cI", commit["hash"])
                    checks = [original_ok(copy, data, key), date == commit["date"]]
                    if not copy["redacted"]:
                        blob = git(args.repo, "rev-parse", f"{commit['hash']}:{copy['original_path_at_commit']}")
                        checks.append(blob == copy["original_git_blob"])
                else:
                    data = (args.repo / copy["original_path_at_commit"]).read_bytes()
                    checks = [original_ok(copy, data, key)]
                good = None if checks[0] is None and all(c for c in checks[1:]) else all(c is True for c in checks)
                unchecked += good is None
                failures += good is False
                print(f"    private repository: {mark(good)}")
    summary = index["summary"]
    print()
    tail = f"; {unchecked} redacted original(s) not checked (pass --key)" if unchecked else ""
    print(f"{summary['documents']} documents, {summary['copies']} copies, {summary['redacted_copies']} redacted; "
          f"{'all checks passed' if not failures else f'{failures} check(s) failed'}{tail}")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
