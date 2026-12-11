# OSF registration: The KP26 Method v1.0.0

> This is the record of the v1.0.0 registration ([osf.io/xte3m](https://osf.io/xte3m/)), kept as registered. Later versions are listed in [`CHANGELOG.md`](../CHANGELOG.md).

*Licence: CC BY-NC-ND 4.0, or a commercial licence. Author: KEYUR SHAILESHKUMAR PATEL, KP26 Research Lab (independent), ORCID 0009-0008-5261-043X.
Conducted independently; not an official Brunel University London project.*

This file holds the exact text to paste into OSF, and the steps to register. It is not a study
preregistration: it registers a **method** (a set of rules and a toolkit), so that every KP26 study can cite
one fixed, timestamped version of it.

## Steps (on osf.io, signed in)

1. **Create project** → Title: *The KP26 Method: a blueprint for checkable AI and computational research*. Category: *Methods and Measures*.
2. In the project: **Add-ons → GitHub** → link `keyur140/kp26-method` (after it is public).
3. **Files → OSF Storage** → upload `kp26-method-v1.0.0.zip` and `kp26-method-v1.0.0.zip.sha256`, built with `python tools/package.py dist` from the v1.0.0 release commit.
4. **License** → *Other* (OSF's list has no CC BY-NC-ND 4.0), pointing to `NOTICE.md`: documents CC BY-NC-ND 4.0, code AGPL-3.0-only, or a commercial licence. Copyright holder: KEYUR SHAILESHKUMAR PATEL. Year: 2026.
5. **Registrations → New registration → Open-Ended Registration**. Paste the summary below. Contributor: KEYUR SHAILESHKUMAR PATEL (ORCID 0009-0008-5261-043X). Affiliation: none (independent). Tags as below.
6. Submit, make it public, and add the registration DOI to `README.md`, `CITATION.cff` and `.zenodo.json` in a new version.

## Title

The KP26 Method: a blueprint for checkable AI and computational research (version 1.0.0)

## Description (short)

The KP26 Method is the working method behind the public KP26 Research Lab repositories. It makes AI and
computational work checkable by anyone through six habits done in code: freeze and register the plan first,
one master seed for all randomness, SHA-256 fingerprints of every file, code writes every number, known-answer
checks before real results, and reporting of everything, including failures. This registration fixes version
1.0.0 of the method text, its seed standard, its 20-item checklist and the kp26kit reference toolkit.

## Summary (Open-Ended Registration)

**What is registered.** Version 1.0.0 of the KP26 Method, as published at https://github.com/keyur140/kp26-method
and deposited here as `kp26-method-v1.0.0.zip`. The method text (METHOD.md, ANY_PROJECT.md, SEED_STANDARD.md,
CHECKLIST.md) is frozen in `freeze/FREEZE.json` with Merkle root

`37b3eaf00e5aab40978d54ecf581437fde33e161eeb536f120e70da89efa0e42`

and every file in the package is listed with its SHA-256 in `SHA256SUMS.txt`. The SHA-256 of the zip is in
`kp26-method-v1.0.0.zip.sha256`, uploaded next to it.

**Where it comes from.** The method was written down on 2026-12-11 from the code of nine public KP26
repositories that already use it, eight of them with their own OSF registrations (H948R, 6H89J, WVUC7, AEVJ8,
839BN, S8RDX, 8EYXK, AMBGF). It describes what those repositories do; it does not change them. Section 7 adds practices taken from the code of three KP26
projects still in development (MEWS, Vidya Open and the Regional Opportunity Finder).

**The six habits.** (1) Write the plan down and freeze it before confirmatory data is opened; (2) derive all
randomness from one master seed, the freeze date, with a separate development seed; (3) fingerprint every
file with SHA-256, with manifests and Merkle roots; (4) code writes every reported number, checked by a number checker; (5) known-answer,
planted-effect and placebo checks before real results; (6) public DECISIONS, DEVIATIONS and ISSUES logs, with
null results reported as prominently as positive ones.

**What it is for.** Any AI, software, data or research project can adopt it in three levels (Checkable,
Honest, Registered), as described in ANY_PROJECT.md, and be scored against the 20-item CHECKLIST.md with a
pointer to evidence for every item.

**Honest limits.** The method makes claims checkable, not true. Fingerprints prove sameness, not correctness.
No KP26 study has yet been rerun end to end by someone outside the lab.

**Changes.** Any change to the frozen text will be released as a new version with a new freeze, a CHANGELOG
entry and a new registration or a linked update; this version stays as registered.

**Licence.** Dual. Method documents CC BY-NC-ND 4.0; kp26kit code AGPL-3.0-only. Either may instead be used under a
commercial licence from KP26 Research Lab (kp26.research.lab@gmail.com).

**AI assistance.** Code and documents were drafted with an AI assistant (Claude, by Anthropic) under the
author's direction. The method and every decision in it are the author's.

## Tags

reproducibility; preregistration; open science; research software; provenance; random seeds; SHA-256; Merkle root; AI evaluation; KP26
