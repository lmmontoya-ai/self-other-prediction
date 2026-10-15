> Maintainer notes, kept for traceability. Numbers here may be older than the public documentation.
> The public documentation is in README.md and docs/ (CLAIMS.md, DATA.md, ERRATA.md, PROVENANCE.md, RERUN.md).
> Dated note, 2026-10-15: the statements below that each copy lists the plain SHA-256 and git blob id of its original, that redactions have five kinds, and that an original is checked against `original_sha256` and `original_git_blob` are outdated. Redacted copies now carry an HMAC commitment instead of a plain hash, blob id or length, and there are eight redaction kinds. See docs/PROVENANCE.md for the current facts.

# Provenance: what the registration dates and hashes show

This note explains how the registration record in [preregistration/](../../preregistration/INDEX.md) was built, what a
reader can check without the private study repository, and what remains a claim by the author.

## Why the history stays private

All registration documents, configurations and analyses behind report v4 were written in one private git repository
(the study repository). Its history also holds raw model outputs (game logs and run stores are tracked files), so it
cannot be published as it is. Instead this repository publishes, for every document that governs a result:

- a copy of the file as it was at a named commit, redacted only where listed in
  [REDACTIONS.md](../../preregistration/REDACTIONS.md);
- the commit hash and commit date of that version, and of the commit that first added the file;
- the SHA-256 of the original bytes at that commit and the git blob id of the same bytes;
- the SHA-256 of the public copy;
- record times (timestamps inside the data) and file times that place each registration before or after the
  collection it governs.

The report's own source is `docs/reports/final_results.html` at commit `cfe83ec` of the study repository.

## How the copies were made

Each original was read with `git show <commit>:<path>`, which returns the bytes git stores (LF line endings). A
working-tree file on Windows can have CRLF line endings and a different hash, so hashes in the index always refer to
the `git show` bytes. The two untracked replication store files were read from disk; their originals have CRLF line
endings and the public copies have LF line endings, which the index notes.

Redactions were limited to five kinds: advisor names (replaced by a role label inside the mark), budget, balance and
account remarks, absolute paths on the author's machine, and salt values. Each one is marked inline. Everything else
is verbatim, including statements that later turned out to be wrong.

## What a reader can verify

- **The copies here are the ones indexed.** `python tools/provenance/verify_registrations.py` recomputes the SHA-256
  of every copy and prints a table of documents, versions, commits, dates and original hashes. It needs only the
  standard library.
- **A copy given to them later is the original.** Anyone who later receives an original (from the author, from an
  escrow reviewer, or from a future release of the history) can compare its SHA-256 with `original_sha256`, or its
  git blob id with `original_git_blob`. `verify_registrations.py --originals DIR` does this for a folder of files.
  For unredacted copies the public file itself must match the original hash, and it does.
- **The private repository, if a reviewer gets access.** `verify_registrations.py --repo PATH` checks every original
  hash, blob id and commit date against a clone of the study repository.
- **Existence by the time of publication.** Once this repository is public on GitHub, the copies and hashes exist no
  later than the public push that added them. That bounds the record from above only; it says nothing about August.
- **Internal consistency.** The index states the order of each registration and the collection it governs, using
  three kinds of time (commit, record and file). A reader can check that the stated orders follow from the times.

## What a reader cannot verify

- **Commit dates.** A git commit date is written by the author's machine and can be set to any value. History can
  also be rewritten: the public FORGE repository's history was rewritten on 2026-10-14, and its tags
  `paper-runs-d1f2675` and `paper-runs-84bc0fe` map the run commits to the new ones. Nothing here proves that a commit
  existed on the date it shows.
- **Record times and file times.** Timestamps inside the data are written by the author's code, and file
  modification times can be changed.
- **The redacted text.** Without the original a reader cannot see what was removed, only where and what kind.
- **Completeness.** A reader cannot check that no other registration or analysis existed. The index lists every
  registration found for the results in report v4.
- **That a document was not read or written earlier than its commit.** Several documents say they were written before
  collection while their first commit is later. Git cannot settle those claims either way.

## Items whose timing evidence is weakest

These are flagged in the index with the class "committed after data were seen" or "committed after collection began":

- `engineering-replication` and its configuration: first committed after all 56 replication games were collected,
  in the same commit as the primary result. Report v4 says the run was registered before looking at either result;
  git can neither confirm nor refute that, and cannot show registration before collection.
- `e13-addendum`: registration and results share one commit, made after the collections of 2026-08-19.
- `phase2-engineering-g1a-iter2-prereg` and the two Engineering phase-2 configurations: first committed after the
  runs they govern. Only file times in the frozen Engineering worktree are earlier.
- `phase2-contracting-g1b-iter3-prereg`: committed with the iteration-3 pass.
- `contracting-s1-addendum`: committed about two minutes after the S1 files began to be written.
- `panel-analysis-amendment` and `phase3-contracting-evidence-12j`: written after collection, before the scores or the
  gate verdict, by their own account.
- `contracting-experiment-plan`: the C3 amendment is post-data by its own label; its fresh validation games began
  19 seconds before the commit that contains it.

## Independent timing evidence: recommendation for the owner

Recorded here as recommendations; none of them has been done.

1. **Export the private repository's GitHub push-event log now.** GitHub records the time each push reached its
   servers, and the author cannot set that time. The events interface keeps roughly the last 90 days, so the pushes
   of late August 2026 leave the window around late November 2026. A saved export, hashed and published, would show
   when each registration commit first reached GitHub, which is independent of the commit dates.
2. **Timestamp the index at release.** An external timestamp of `preregistration/INDEX.json` (for example
   OpenTimestamps) or an archived release with a DOI proves that the record existed from the release date on.
3. **Escrow.** Give one reviewer read access to the study repository, or a git bundle of it, so that the commit ids,
   blob ids and hashes can be checked against the full history with `verify_registrations.py --repo`.
