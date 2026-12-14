# State of the art in checkable research, and where the KP26 Method stands

**Date:** 14 December 2026
**Written by:** Claude (Anthropic; model Claude Fable 5.2), an AI assistant, at the request of Keyur Shaileshkumar Patel, KP26 Research Lab (independent), ORCID 0009-0008-5261-043X
**Covers:** the KP26 Method and kp26kit at version 1.2.2
**Licence:** CC BY-NC-ND 4.0, or a commercial licence, like the other documents in this repository

> **Read this first.** This report was written by an AI model that also helped build kp26kit. It is not an
> independent review. Its purpose is to set the method beside the published state of the art, with references
> anyone can check, and to say plainly what is proven, what is only claimed, and what is missing. How the
> references were checked is described in [section 9](#9-how-this-report-was-made).

## 1. Summary

1. **The problem is real and measured.** Large studies show that many published results cannot be reproduced,
   that shared code often does not run, and that numbers in papers often do not match their own statistics
   [1–9].
2. **The state of the art is a set of separate tools and standards.** Registration fixes the plan before the
   data [10–14]. Workflow and environment tools make runs repeatable [20–26]. Packaging standards describe what
   was done [16–19]. Supply-chain security proves where a file came from [27–33]. Reporting checklists cover
   machine learning [34–39]. Each solves one part.
3. **KP26 invents none of these parts.** It joins six of them into one routine that a single person can run
   with no installed dependency, and it adds a test of that routine against deliberate attacks.
4. **What is shown.** On its own smallest example, 28 of 34 controlled attacks were detected by the check that
   was asked, and the 6 misses are documented with what closes each one. 319 automated tests pass.
5. **What is not shown.** Nobody outside the lab has rerun a KP26 study. The method has not been compared with
   other workflows on real projects. The attacks were chosen by the author and an AI assistant. The method makes
   a claim checkable; it does not make it true.

## 2. Words used in this report

| Word | Meaning here |
|---|---|
| Reproducible | The same data and the same code give the same result when someone runs them again [1] |
| Replicable | A new study with new data reaches a consistent result [1] |
| Registration | A plan written, dated and stored before the results are known [10, 14] |
| Fingerprint (hash) | A short code computed from a file. If one byte changes, the code changes. SHA-256 is the standard used here [40] |
| Merkle root | One fingerprint that stands for a whole list of files, built as a tree of fingerprints [41, 42] |
| Provenance | A record of where a file came from and how it was made [27] |
| Attestation | A signed statement of provenance that others can verify [27, 29] |
| Seed | The starting number of a random generator. The same seed gives the same "random" numbers |

## 3. The problem, in numbers

- **People cannot reproduce results.** In a 2016 survey of 1,576 researchers by *Nature*, more than 70% had
  tried and failed to reproduce another scientist's experiment, and more than half had failed to reproduce
  their own [2].
- **Replications often fail.** A collaboration repeated 100 psychology studies. 97% of the originals reported a
  significant result; 36% of the replications did [3].
- **Shared code often does not run.** Of more than 9,000 R files from over 2,000 replication datasets, 74%
  failed when first run, and 56% still failed after automatic cleaning [4]. Of about 860,000 Jupyter notebooks
  with a clear run order, 24% ran without error and 4% gave the same results [5].
- **Numbers in papers contain errors.** A check of more than 250,000 p-values found that about half of the
  papers had at least one value that did not match its own test statistic, and about one in eight had an error
  that may have changed the conclusion [6].
- **Flexible analysis produces false results.** Choosing the analysis after seeing the data can make almost
  anything look significant [7], and presenting a hypothesis formed after the results as if it came first has a
  name, HARKing [8].
- **Machine learning has its own version.** A survey found data leakage, where information from the test data
  reaches the model, in 294 papers across 17 fields [34]. Results also move with the random seed and other
  sources of variation, so a single run can mislead [35, 36].

The US National Academies reviewed this evidence in 2019 and recommended that researchers share data, code and
a clear description of every step needed to repeat the work [1].

## 4. The state of the art, strand by strand

### 4.1 Fixing the plan before the results

**Preregistration** stores a time-stamped plan before the data are analysed, so prediction can be told apart
from explanation after the fact [10, 11]. **Registered Reports** go further: a journal reviews the plan and
accepts the paper before the results exist [12]. The effect is visible: in one comparison, 96% of standard
psychology papers reported a positive result for their first hypothesis, against 44% of Registered Reports [13].

The **TOP Guidelines** are the main policy framework. The 2015 version set eight standards for journals [14].
The update, **TOP 2025**, was published in 2026 [15]. It names its goal as the verifiability of research claims
and sorts its standards into three groups: Research Practices (seven practices, each at three levels:
Disclosed, Shared and Cited, Certified), Verification Practices (results transparency and computational
reproducibility) and Verification Studies (study designs and publication formats that support verification,
such as replications and Registered Reports) [15].

*Limit of this strand:* a registration is a document. Nothing in it stops the code from changing afterwards
unless someone compares the two.

### 4.2 Making data and software findable and reusable

The **FAIR principles** ask that data be findable, accessible, interoperable and reusable [16]. **FAIR4RS**
applies them to research software [17, 18]. **Software citation principles** and the **Citation File Format**
make software citable [43, 44]. Archives such as Zenodo and OSF give a permanent identifier (DOI) to a fixed
copy.

### 4.3 Packaging what was done

**RO-Crate** packs research files together with a machine-readable description [19]; its version 1.2 was
released in 2025 [45]. **Workflow Run RO-Crate** records one run of a workflow: inputs, outputs, code and
parameters [46]. These build on the W3C provenance model [47].

### 4.4 Repeating a run

- **Workflow managers** such as Snakemake describe each step and rerun only what changed [20].
- **Data versioning** tools such as DataLad and DVC track large files by fingerprint next to the code [21, 48].
- **Containers** such as Docker freeze the software environment [22]. **Functional package managers** such as
  Nix and Guix aim at environments that rebuild bit for bit [49, 50]. ReproZip captures what a run actually
  used [23].
- **Dynamic documents** such as knitr and Quarto compute the numbers in a report from code, so nobody retypes
  them [51, 52]. This follows the long-standing call for reproducible computational research [24–26].
- **Experiment trackers** such as MLflow log parameters, metrics and models for each run [53].

*Limit of this strand:* these tools make a run repeatable. They do not, by themselves, say whether the plan was
fixed first, or prove that the published files are the ones that were produced.

### 4.5 Proving where a file came from

This strand comes from software security, not from science.

- **Reproducible builds:** the same source must give the same bytes, so anyone can check a binary against its
  source [28].
- **in-toto** records each step of a build as a signed statement [29]. **Sigstore** makes signing practical with
  short-lived keys and a public transparency log [30].
- **Transparency logs** use Merkle trees so that a published record cannot be changed quietly [41, 42].
- **SLSA** is a framework of levels for build and source integrity. Version 1.2, of November 2025, added a
  Source track beside the Build track [27]. At Build level 1 provenance exists; at level 2 it is signed by a
  hosted build platform; at level 3 the platform is hardened [27].
- **NIST's Secure Software Development Framework** lists the practices expected of a software producer [31].
- **On the web**, Subresource Integrity lets a page state the fingerprint of a script it loads [32]. A draft
  for signature-based integrity is in incubation [33].

*Limit of this strand:* provenance proves which code produced a file. It says nothing about whether the science
in it is right.

### 4.6 Reporting standards for machine learning

The NeurIPS reproducibility programme introduced a checklist for papers [37]. **REFORMS** gives 32 questions for
science that uses machine learning, agreed by 19 researchers [38]. Life-science journals set bronze, silver and
gold levels [39]. **Model cards** and **datasheets** describe models and datasets [54, 55]. A 2025 overview
lists the remaining barriers: missing code and data, sensitivity to randomness, and weak incentives [9]. The
NIST AI Risk Management Framework and the EU AI Act add governance: the Act requires automatic logging for
high-risk systems (Article 12) [56, 57].

### 4.7 AI systems that do the research

Language models now draft code, run experiments and write papers [58]. Two benchmarks measure how well agents
reproduce published work. On **CORE-Bench** (270 tasks from 90 papers), the best agent at publication solved
about one fifth of the hardest tasks [59]; a 2026 follow-up reports that the benchmark was later saturated and
revised [60]. On **PaperBench** (20 ICML 2024 papers), the best agent reached about 21% [61]. Critics warn
that AI tools can give a feeling of understanding that the evidence does not support [62].

*The gap this opens:* if an AI model writes the analysis, who guards the plan, the fingerprints and the
numbers? Most of the tools above assume a human wrote the code.

## 5. What the KP26 Method is

The method is six habits and a small toolkit (kp26kit: Python standard library only, no installed dependency).

| Habit | What the toolkit does | Strand it comes from |
|---|---|---|
| 1. Freeze the plan first | Writes a lock file with the SHA-256 of the plan, code and templates, and a path-bound Merkle root. Reports any changed, missing or added file | 4.1, 4.5 |
| 2. One master seed | Derives every random stream from one seed by name | 4.4, 4.6 |
| 3. Fingerprint everything | Lists every file with its SHA-256; a rerun must give the same bytes | 4.5 |
| 4. Code writes every number | Fills the report from a facts file and traces each number back to it | 4.4 |
| 5. Proof first | Runs the analysis on cases with known answers before the real data; guards against future-data leakage | 4.6 |
| 6. Report everything | Prints the result whether or not it matches the plan; keeps a list of known issues | 4.1 |

Around these: releases are built by a public workflow and carry a signed build attestation (Sigstore, through
GitHub's attestation service); each release is archived on Zenodo with a DOI; the method text of version 1.0.0
is registered on OSF (DOI 10.17605/OSF.IO/XTE3M). An optional assistant, the Wizard, lets an AI model draft code
under fixed rules: the AI may write only to `src/`, `tests/` and `report/`, and may never write a lock, a
fingerprint or a checksum file. A failed AI call is reported as a failure, never as a success.

The author's stated position is that KP26 claims **integration, not invention**. Every part in the table existed
before. This report found nothing that contradicts that position, and nothing that supports a stronger one.

## 6. Where KP26 stands against the state of the art

| Question | State of the art | KP26 at v1.2.2 | Honest reading |
|---|---|---|---|
| Is the plan fixed before results? | Registration on a public registry; Registered Reports with peer review [10–13] | Local freeze of plan and code; OSF registration of the method text | The freeze binds the code to the plan, which a registration alone does not. But a local lock can be rebuilt; only the copy stored outside counts. No peer review of plans |
| Can a rerun be compared exactly? | Reproducible builds; workflow managers [20, 28] | Byte-identical results required, checked by fingerprint | Shown for the example on Python 3.10 to 3.13. Real studies with numerical libraries or GPUs often cannot be byte-identical, and the method then relies on pinned versions |
| Is the environment captured? | Containers, Nix, Guix [22, 49, 50] | Not captured. Zero dependencies in the kit itself | A gap for studies that use other libraries |
| Are reported numbers computed? | Dynamic documents [51, 52] | Report rendered from facts, with a trace check | Comparable in aim; far smaller in features |
| Is provenance signed? | SLSA levels, Sigstore, in-toto [27, 29, 30] | Signed build attestation on releases | Not assessed against SLSA by anyone. Lock files themselves are not signed |
| Is the package described for machines? | RO-Crate, CodeMeta, CFF [19, 44] | CITATION.cff and Zenodo metadata | No RO-Crate export |
| Is AI-written code controlled? | Little that is standard; benchmarks measure ability, not control [59–61] | Write guard, code screen, chained run log, cleaned environment | A screen, not a sandbox. AI-written code still runs on the user's computer |
| Has anyone independent verified it? | TOP 2025 "Certified" level; Registered Reports [12, 15] | No | The largest gap |

Mapped to TOP 2025 [15], a KP26 study that publishes its repository would **disclose and share** its plan,
analysis code, materials and results. It would not reach **Certified** on any practice, because no party
independent of the author checks it. The same holds for the Verification Practice of computational
reproducibility: KP26 makes the check a single command, but the check has so far been run only by its author.

## 7. The evidence

Everything in this section can be rerun from the repository.

**7.1 Tests.** 319 automated tests pass on Python 3.13. They include known-answer vectors for SHA-256,
hand-built Merkle roots, and 107 adversarial tests written after a source-code review of version 1.2.0. The
tests were written by the same people as the code.

**7.2 The break-it evaluation.** `examples/hello-kp26-world/break_it.py` makes 34 controlled attacks on
throw-away copies of the smallest KP26 project, plus one control where nothing is wrong.

| Area | Attacks | Detected | Missed by the check asked |
|---|---|---|---|
| Freeze (plan, code, lock file, seed) | 11 | 8 | 3 |
| Numbers (report, trace, facts) | 6 | 5 | 1 |
| Offline app (release list) | 5 | 4 | 1 |
| Guards (future data, two seeds, blinding) | 3 | 3 | 0 |
| Wizard (what AI output may write or run) | 9 | 8 | 1 |
| **Total** | **34** | **28** | **6** |

The six misses, and what closes each:

| Missed attack | Why one local check cannot see it | What closes it |
|---|---|---|
| A file added outside every watched folder | The freeze watches only the folders it was told to | Watch more folders; fingerprint the whole repository |
| The plan changed and the whole lock rebuilt | A lock file cannot vouch for itself | The Merkle root stored outside (OSF, Zenodo, attestation); a rerun |
| The master seed changed inside the lock | The root covers the files, not the seed field | The lock file's own fingerprint; a rerun. A known issue (K5) |
| Facts, report and trace forged together | They agree with each other | The fingerprints of the published results; a rerun |
| The app's release list rebuilt | The list is not signed | A signature, which the example does not have |
| AI-written code that empties the tests | Writing a file is what ordinary code does | Freezing `tests/`; a person reading the change; a sandbox, which does not exist yet |

The evaluation also found one real fault in kp26kit: AI-written code could call the freeze through a renamed
import. It was fixed in 1.2.2 and has a test.

**7.3 The offline app.** The example's result is also shipped as an installable web app with no outside
address. In Chromium on 14 December 2026, it worked with the network off, its in-browser check matched all 9
files with the release list, and a changed update was refused. This was checked by hand with a script, in one
browser, and is not part of the automated tests.

**7.4 What this evidence does and does not support.**
It supports: *on the cases tried, the checks detect the changes they were built to detect, and the method is
open about the ones they cannot.*
It does not support: that the method improves research outcomes, that it is better than other workflows, that
no other attack works, or that any study made with it is correct.

## 8. Gaps, in order of importance

1. **No outside rerun.** Until someone outside the lab reruns a KP26 study from the public files, every claim
   here rests on the author's own checks. This is issue M1 and has been the top open item since version 1.0.0.
2. **No independent review** of the security fixes or of the evaluation's choice of attacks (S9, K9).
3. **No comparison.** There is no study of KP26 against, for example, a Snakemake and container workflow on the
   same project.
4. **No environment capture** and no sandbox for AI-written code (S8).
5. **Locks are not signed**, and the seed field is outside the Merkle root (K5).
6. **No RO-Crate export**, so the packages are not readable by tools that expect that standard.
7. **Later versions are not registered.** The OSF registration covers version 1.0.0 only (M6).
8. **The live services were never called in tests.** The AI and publishing calls are tested against stand-ins
   (W1).

Reasonable next steps follow directly: invite one outside rerun of the Hello World example and publish the
result whatever it is; add signed locks; add an RO-Crate export; run AI-written code in a container.

## 9. How this report was made

- **Date and author.** Written on 14 December 2026 by Claude (model Claude Fable 5.2), which also wrote much of
  the kp26kit code under the author's direction. Treat it as a self-assessment with references.
- **References with a DOI** were checked on the day of writing against the OpenAlex index: title, first author,
  year and venue were compared with the entry below. Every DOI in the list resolved to the stated work.
- **Standards and project pages** (SLSA, RO-Crate 1.2, Subresource Integrity, signature-based integrity, the
  EU AI Act, the tools' own sites) were located by web search. The session could not open slsa.dev or cos.io
  directly, so statements about SLSA levels and TOP 2025 rest on search results from the official pages and on
  the published abstract of the TOP 2025 paper. They are kept general for that reason.
- **Figures quoted from papers** are the headline figures of those papers. Readers should open the source
  before reusing a number.
- **Statements about KP26** come from the repository at version 1.2.2: its tests, `ISSUES.md`, `SECURITY.md`
  and `examples/hello-kp26-world/evaluation/EVALUATION.md`.
- **Not done:** no systematic literature search, no contact with the authors of any cited work, no test of any
  other tool. The choice of what to include is the writer's.

## References

1. National Academies of Sciences, Engineering, and Medicine. *Reproducibility and Replicability in Science.* National Academies Press, 2019. https://doi.org/10.17226/25303
2. Baker M. 1,500 scientists lift the lid on reproducibility. *Nature* 533, 452–454 (2016). https://doi.org/10.1038/533452a
3. Open Science Collaboration. Estimating the reproducibility of psychological science. *Science* 349, aac4716 (2015). https://doi.org/10.1126/science.aac4716
4. Trisovic A, Lau MK, Pasquier T, Crosas M. A large-scale study on research code quality and execution. *Scientific Data* 9, 60 (2022). https://doi.org/10.1038/s41597-022-01143-6
5. Pimentel JF, Murta L, Braganholo V, Freire J. A large-scale study about quality and reproducibility of Jupyter notebooks. *MSR 2019*, 507–517. https://doi.org/10.1109/MSR.2019.00077
6. Nuijten MB, Hartgerink CHJ, van Assen MALM, Epskamp S, Wicherts JM. The prevalence of statistical reporting errors in psychology (1985–2013). *Behavior Research Methods* 48, 1205–1226 (2016). https://doi.org/10.3758/s13428-015-0664-2
7. Simmons JP, Nelson LD, Simonsohn U. False-positive psychology. *Psychological Science* 22, 1359–1366 (2011). https://doi.org/10.1177/0956797611417632
8. Kerr NL. HARKing: hypothesizing after the results are known. *Personality and Social Psychology Review* 2, 196–217 (1998). https://doi.org/10.1207/s15327957pspr0203_4
9. Semmelrock H, et al. Reproducibility in machine-learning-based research: overview, barriers, and drivers. *AI Magazine* 46, e70002 (2025). https://doi.org/10.1002/aaai.70002
10. Nosek BA, Ebersole CR, DeHaven AC, Mellor DT. The preregistration revolution. *PNAS* 115, 2600–2606 (2018). https://doi.org/10.1073/pnas.1708274114
11. Hardwicke TE, Wagenmakers E-J. Reducing bias, increasing transparency and calibrating confidence with preregistration. *Nature Human Behaviour* 7, 15–26 (2023). https://doi.org/10.1038/s41562-022-01497-2
12. Chambers CD, Tzavella L. The past, present and future of Registered Reports. *Nature Human Behaviour* 6, 29–42 (2022). https://doi.org/10.1038/s41562-021-01193-7
13. Scheel AM, Schijen MRMJ, Lakens D. An excess of positive results: comparing the standard psychology literature with Registered Reports. *Advances in Methods and Practices in Psychological Science* 4(2) (2021). https://doi.org/10.1177/25152459211007467
14. Nosek BA, et al. Promoting an open research culture. *Science* 348, 1422–1425 (2015). https://doi.org/10.1126/science.aab2374
15. Grant S, Corker KS, Mellor DT, Stewart S, et al. TOP 2025: an update to the Transparency and Openness Promotion Guidelines. *Research Integrity and Peer Review* 11, 40 (2026). https://doi.org/10.1186/s41073-026-00223-0
16. Wilkinson MD, et al. The FAIR Guiding Principles for scientific data management and stewardship. *Scientific Data* 3, 160018 (2016). https://doi.org/10.1038/sdata.2016.18
17. Barker M, et al. Introducing the FAIR Principles for research software. *Scientific Data* 9, 622 (2022). https://doi.org/10.1038/s41597-022-01710-x
18. Chue Hong NP, Katz DS, Barker M, et al. FAIR Principles for Research Software (FAIR4RS Principles), version 1.0. Research Data Alliance. https://doi.org/10.15497/RDA00068
19. Soiland-Reyes S, et al. Packaging research artefacts with RO-Crate. *Data Science* 5, 97–138 (2022). https://doi.org/10.3233/DS-210053
20. Mölder F, et al. Sustainable data analysis with Snakemake. *F1000Research* 10, 33 (2021). https://doi.org/10.12688/f1000research.29032.2
21. Halchenko YO, et al. DataLad: distributed system for joint management of code, data, and their relationship. *Journal of Open Source Software* 6(63), 3262 (2021). https://doi.org/10.21105/joss.03262
22. Boettiger C. An introduction to Docker for reproducible research. *ACM SIGOPS Operating Systems Review* 49, 71–79 (2015). https://doi.org/10.1145/2723872.2723882
23. Chirigati F, Rampin R, Shasha D, Freire J. ReproZip: computational reproducibility with ease. *SIGMOD 2016*, 2085–2088. https://doi.org/10.1145/2882903.2899401
24. Peng RD. Reproducible research in computational science. *Science* 334, 1226–1227 (2011). https://doi.org/10.1126/science.1213847
25. Sandve GK, Nekrutenko A, Taylor J, Hovig E. Ten simple rules for reproducible computational research. *PLoS Computational Biology* 9, e1003285 (2013). https://doi.org/10.1371/journal.pcbi.1003285
26. Stodden V, et al. Enhancing reproducibility for computational methods. *Science* 354, 1240–1241 (2016). https://doi.org/10.1126/science.aah6168
27. SLSA: Supply-chain Levels for Software Artifacts, specification v1.2 (November 2025). https://slsa.dev/spec/v1.2/
28. Lamb C, Zacchiroli S. Reproducible builds: increasing the integrity of software supply chains. *IEEE Software* 39(2), 62–70 (2022). https://doi.org/10.1109/MS.2021.3073045
29. Torres-Arias S, Afzali H, Kuppusamy TK, Curtmola R, Cappos J. in-toto: providing farm-to-table guarantees for bits and bytes. *USENIX Security 2019*, 1393–1410. https://www.usenix.org/conference/usenixsecurity19/presentation/torres-arias
30. Newman Z, Meyers JS, Torres-Arias S. Sigstore: software signing for everybody. *ACM CCS 2022*, 2353–2367. https://doi.org/10.1145/3548606.3560596
31. Souppaya M, Scarfone K, Dodson D. Secure Software Development Framework (SSDF) version 1.1. NIST SP 800-218 (2022). https://doi.org/10.6028/NIST.SP.800-218
32. W3C. Subresource Integrity. Recommendation (2016), https://www.w3.org/TR/SRI/ ; next version, Working Draft of 20 March 2026, https://www.w3.org/TR/SRI-2/
33. WICG. Signature-based Integrity (draft community group report, not a W3C standard). https://wicg.github.io/signature-based-sri/
34. Kapoor S, Narayanan A. Leakage and the reproducibility crisis in machine-learning-based science. *Patterns* 4, 100804 (2023). https://doi.org/10.1016/j.patter.2023.100804
35. Henderson P, et al. Deep reinforcement learning that matters. *AAAI 2018*. https://doi.org/10.1609/aaai.v32i1.11694
36. Bouthillier X, et al. Accounting for variance in machine learning benchmarks. *MLSys 2021*. https://arxiv.org/abs/2103.03098
37. Pineau J, et al. Improving reproducibility in machine learning research (a report from the NeurIPS 2019 reproducibility program). *Journal of Machine Learning Research* 22(164), 1–20 (2021). https://jmlr.org/papers/v22/20-303.html
38. Kapoor S, et al. REFORMS: consensus-based recommendations for machine-learning-based science. *Science Advances* 10, eadk3452 (2024). https://doi.org/10.1126/sciadv.adk3452
39. Heil BJ, et al. Reproducibility standards for machine learning in the life sciences. *Nature Methods* 18, 1132–1135 (2021). https://doi.org/10.1038/s41592-021-01256-7
40. NIST. Secure Hash Standard (SHS). FIPS PUB 180-4 (2015). https://doi.org/10.6028/NIST.FIPS.180-4
41. Merkle RC. A digital signature based on a conventional encryption function. *CRYPTO '87*, LNCS 293, 369–378 (1988). https://doi.org/10.1007/3-540-48184-2_32
42. Laurie B, Langley A, Kasper E. Certificate Transparency. RFC 6962 (2013). https://doi.org/10.17487/RFC6962 ; version 2.0: RFC 9162 (2021). https://doi.org/10.17487/RFC9162
43. Smith AM, Katz DS, Niemeyer KE, FORCE11 Software Citation Working Group. Software citation principles. *PeerJ Computer Science* 2, e86 (2016). https://doi.org/10.7717/peerj-cs.86
44. Druskat S, et al. Citation File Format. Zenodo. https://doi.org/10.5281/zenodo.1003149
45. RO-Crate Metadata Specification 1.2 (2025). https://w3id.org/ro/crate/1.2
46. Leo S, et al. Recording provenance of workflow runs with RO-Crate. *PLoS ONE* 19(9), e0309210 (2024). https://doi.org/10.1371/journal.pone.0309210
47. W3C. PROV-O: The PROV Ontology. Recommendation (2013). https://www.w3.org/TR/prov-o/
48. DVC (Data Version Control), project site. https://dvc.org
49. Nix, project site. https://nixos.org
50. GNU Guix, project site. https://guix.gnu.org
51. knitr, project site. https://yihui.org/knitr/
52. Quarto, project site. https://quarto.org
53. MLflow, project site. https://mlflow.org
54. Mitchell M, et al. Model cards for model reporting. *FAT\* 2019*, 220–229. https://doi.org/10.1145/3287560.3287596
55. Gebru T, et al. Datasheets for datasets. *Communications of the ACM* 64(12), 86–92 (2021). https://doi.org/10.1145/3458723
56. Tabassi E. Artificial Intelligence Risk Management Framework (AI RMF 1.0). NIST AI 100-1 (2023). https://doi.org/10.6028/NIST.AI.100-1
57. Regulation (EU) 2024/1689 of the European Parliament and of the Council (Artificial Intelligence Act), Article 12. https://eur-lex.europa.eu/eli/reg/2024/1689/oj
58. Lu C, et al. The AI Scientist: towards fully automated open-ended scientific discovery. arXiv:2408.06292 (2024). https://arxiv.org/abs/2408.06292
59. Siegel ZS, Kapoor S, Nadgir N, Stroebl B, Narayanan A. CORE-Bench: fostering the credibility of published research through a computational reproducibility agent benchmark. arXiv:2409.11363 (2024). https://arxiv.org/abs/2409.11363
60. Nadgir N, Kapoor S, et al. Life after benchmark saturation: a case study of CORE-Bench. arXiv:2606.26158 (2026). https://arxiv.org/abs/2606.26158
61. Starace G, et al. PaperBench: evaluating AI's ability to replicate AI research. *ICML 2025*. https://arxiv.org/abs/2504.01848
62. Messeri L, Crockett MJ. Artificial intelligence and illusions of understanding in scientific research. *Nature* 627, 49–58 (2024). https://doi.org/10.1038/s41586-024-07146-0

**KP26 records:** repository https://github.com/keyur140/kp26-method ; Zenodo, version 1.0.0, https://doi.org/10.5281/zenodo.25094075 ; OSF registration, https://doi.org/10.17605/OSF.IO/XTE3M
