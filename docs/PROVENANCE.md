# Provenance: gates, registrations and what a reader can check

This page states how the report studies were gated and registered, and what a reader can check now.
It sums up three files. Read them for the full record:

- `preregistration/INDEX.md` and `preregistration/INDEX.json`: one entry per registration document and copy, with commit dates, the SHA-256 of each public copy, and, for each original, a plain SHA-256 (unredacted copies) or a keyed commitment (redacted copies).
- `docs/notes/gates.md`: each gate rule, its outcome, and the record that holds the outcome.
- `docs/notes/provenance_timestamps.md`: how the copies were made, and what the dates and hashes can and cannot prove.

Registration status for each private-goal analysis is in `docs/notes/goals_registration_status.md`.

Words used below:

- Gate: a pass or stop rule. A study runs on only if its gate passes.
- Registration: a dated plan for a study, with its rules and thresholds. Some registrations are plain configuration files.
- Post hoc: made after the data were seen. A post hoc analysis is not a test of a prior registration.
- SHA-256: a short fingerprint of a file. Equal files have equal values.

## The gate record

Four gate layers stand behind the report. Each layer had to pass before the next work ran.
Full rules, records and record hashes are in `docs/notes/gates.md`.

1. **Distinctness (Q0): do the models act differently at the same decision?**
   Office passed in two forms (8 models, then 10 models: 42 of 45 pairs in the second form).
   Engineering passed (corrected rate 0.818 against a 0.55 bar).
   Contracting passed two of three rules and failed the third (median victim loss 0 against a bar of 10). That third rule was then redefined in a post-data amendment and passed on 24 fresh games (77 against 10). The report gate record names the amendment as post-data.
   Figure 3 in the report is not a gate. It is a later summary of the three banks, with no registration.

2. **Fixed state: does the goal change action at a fixed state?**
   Office passed. Contracting passed at the third bank version (0.3215 bits as first recorded; 0.245 bits after a post hoc recalibration; the bar was 0.05 bits). Engineering failed its first wording and passed its second, operational wording.
   A private-goal campaign in a setting opened only after this gate passed.

3. **Live goal versus matched label (Figure 11): does a goal move behavior in free play?**
   Office first stopped under one rule, then passed under a new symmetric rule on a fresh collection (mean 0.184 bits; the bar was 0.15 bits). The report omits this bar; see [ERRATA.md](ERRATA.md).
   Contracting stopped (0.002 bits against a 0.05-bit bar). Its later stages were not run, and the report runs no Contracting transfer test.
   Engineering stopped under its main rule (mean 0.096 bits; the bar was 0.099 bits, and the lower interval bound did not clear it). A sensitivity check disagreed. That conflict started a 60-game repeat run. The repeat stopped at 56 of 60 games and has not been analyzed. The Engineering transfer test was not run.

4. **Registered predictions on the private-goal data.**
   Counts versus ordered evidence passed as registered (+0.012 bits, within the 0.038-bit limit).
   The Office belief test passed as registered (+0.102 at 40 decisions).
   The transfer test failed its registered rule: real-goal examples did not beat counts by the needed 0.038 bits (+0.006 bits). That fail is a main report result.
   Other registered tests cover the panel, the perspective study, reasoning, being watched and model names. `docs/notes/gates.md` lists each rule and outcome.

Registered minimum effects used above: Office 0.15 bits, Contracting 0.05 bits, Engineering 0.099 bits, and a smallest effect of interest of 0.038 bits for the prediction tests.

## The registration index in short

`preregistration/` holds copies of each registration, amendment, registered configuration and gate rule behind report version 4.
The private study repository stays private because it also holds raw model outputs. These copies, dates and hashes are the public record.

- 47 documents, 75 copies. When a document changed in a way that matters for timing, the index holds an early version and the version at the report source commit (`cfe83ec`).
- 59 copies are redacted, in 38 documents. See the redaction policy below.
- Each copy lists: the commit it came from and its commit date, and the SHA-256 of the public copy.
- An unredacted copy also lists the plain SHA-256 of the original bytes, the git blob id of the same bytes, and the original length. For an unredacted copy, the original and the public copy are the same bytes (two untracked originals differ in line endings only, as their notes say).
- A redacted copy lists none of those three values for its original. It lists only `original_hmac_sha256`: an HMAC-SHA256 commitment to the original bytes, made with one private random 256-bit key that the author keeps outside every repository. A plain hash, blob id or length would let a reader confirm a guess at the hidden text by hashing the guess. The keyed commitment does not. No plain hash of a redacted original is public anywhere in this repository.
- Times in the index are UTC. "Commit" is a git commit time, "record" is a time written inside the data, and "file" is a file change time. The author's machine recorded each kind.

Timing classes for the 47 documents:

| Timing class | Documents |
|---|---:|
| Registered before collection | 22 |
| Registered before collection; amended after data were seen (labelled) | 13 |
| Committed after collection began, before analysis | 3 |
| Committed after data were seen | 7 |
| Not a registration | 2 |

So 35 documents were in place before their collection, and 10 were first committed after collection began or after data were seen.
Some analyses in the report were post hoc. Examples: the Contracting census and hedge split, the Figure 14 bottom panel, the 97% count-based rule, and two Figure 15 support analyses. Each case is named in [ERRATA.md](ERRATA.md) and in `docs/notes/goals_registration_status.md`.

## The weakest items, stated plainly

These items have the weakest timing evidence. The index flags each one.

- The Engineering repeat-run registration and its configuration were first committed after all 56 collected games, in the same commit as the main result. The report says the run was registered before a look at either result. Git can neither confirm nor refute that claim. Git cannot show registration before collection.
- The model-name addendum (`e13-addendum`) was committed in the same commit as its results, after collection.
- One Engineering fixed-state registration and two Engineering configurations were first committed after the runs they govern. Only file times in a frozen work area are earlier.
- One Contracting fixed-state registration was committed with its pass result.
- One Contracting summary addendum was committed about 2 minutes after its files began to be written.
- Two amendments were written after collection and, by their own account, before scores or a gate verdict were known.
- The Contracting distinctness amendment is post-data by its own label. Its fresh check games began 19 seconds before the commit that holds the amendment.

Two further timing cases matter for the results. The Office symmetric gate rule was written after a first stop result and before the repeat collection. The Engineering block sensitivity check was added during collection and before the result was read. See [ERRATA.md](ERRATA.md).

## What a reader can verify

Check that the copies here are the copies in the index:

```bash
python tools/provenance/verify_registrations.py
```

The script recomputes the SHA-256 of each public copy in `preregistration/` and prints one row per copy: document, version, commit, commit date, a pass or fail mark, a redaction mark, and the value held for the original (its plain SHA-256, or its HMAC commitment if the copy is redacted).
It needs only the Python standard library. It ends with the counts (47 documents, 75 copies, 59 redacted; all checks passed) and exits with status 1 if any check fails.

Two more modes exist for an auditor who receives the originals:

- `python tools/provenance/verify_registrations.py --key FILE --originals DIR`: check original files given to you against the index. The files must use the same relative names as the copies. Unredacted originals are checked against their plain SHA-256, length and blob id. Redacted originals are checked against their HMAC commitments, which needs the key file (64 hex characters) that the author gives with the originals.
- `python tools/provenance/verify_registrations.py --key FILE --repo PATH`: the same checks against a clone of the private study repository, with each commit date checked as well.

Without `--key`, those modes still check the unredacted originals and report each redacted original as "not checked (needs --key)", with a count at the end.

A reader can also check:

- That this record existed by the time this repository was made public. The public push gives a latest date for the copies and hashes. It gives no proof for the August 2026 dates.
- That the stated order of registration and collection follows from the commit, record and file times in the index.
- The tier-2 hashes in `data/restricted/`, for any delivered copy. See [DATA.md](DATA.md).

## What rests on the author's word

- Commit dates in a private history. A git commit date is written by the author's machine and can be set to any value. History can also be rewritten. Nothing here proves that a commit existed on the date it shows.
- Record times and file times. Code writes one kind and the file system writes the other. Each kind can be changed.
- The redacted text. With no original, a reader can see where text was removed and what kind it was, but not the text itself.
- Completeness. A reader cannot check that no other registration or analysis existed. The index lists each registration found for the results in report version 4.
- Claims that a document was written before collection when its first commit is later. Git cannot settle those claims in either direction.

`docs/notes/provenance_timestamps.md` records three steps that could add outside timing proof in future. None of them has been done: save the private repository push-event log, add an outside timestamp to the index at release, and give one reviewer access to the private history as escrow.

## Redaction policy

Redactions remove eight kinds of text, and nothing else. All other text is verbatim, even text that later turned out to be wrong.
Counts below are the marks in the 59 redacted copies, as listed in `preregistration/REDACTIONS.md`.

- Name (20 marks): the name of an advisor. The copy shows a role label, "an advisor", in its place.
- Budget note (1,330 marks): budget, cap, ceiling, estimate and spend amounts, three cost tables, and one sentence on a remaining budget. Model list prices per million tokens stay.
- Account note (8 marks): remarks on the author's provider account.
- Private path (8 marks): absolute paths on the author's machine and the name of a private worktree. The relative part after the mark stays.
- Salt (15 marks): hex salt values used for seeded selection and shuffling. The configuration keys stay. Two human-readable salt constants are not redacted, because `configs/goal_campaigns.json` publishes them for reruns and they only fix an order.
- Model text (30 marks): three short excerpts of model reasoning quoted in the phase-3 campaign copies, one mark per line. Model outputs are not published in this repository.
- Hash of a redacted original (1 mark): the SHA-256 pin `parent.config_sha256` in the Engineering L4 configuration. It is the hash of the redacted Engineering trio campaign configuration, so publishing it would let a reader test a guess at that file's budget lines and salts.
- Venue (1 mark): the name of a publication venue, in the G1a floor provenance record.

Study-level spend totals appear in `configs/costs.json` for rerun planning, while the copies redact budget caps, estimates and account remarks.
Each redaction is marked in the copy, for example `[redacted: name, an advisor]` or `[redacted: model text]`.
`preregistration/REDACTIONS.md` lists each redaction by copy and line.
In JSON copies, a removed number, salt or hash becomes a string with the same mark, so the file stays valid JSON.
