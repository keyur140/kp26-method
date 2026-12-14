<p align="center">
  <img src="https://capsule-render.vercel.app/api?type=waving&color=0:257DE0,50:6C5CE7,100:F47230&height=150&section=header&text=The%20KP26%20Wizard&fontColor=ffffff&fontSize=44&desc=An%20AI%20may%20draft.%20Only%20the%20core%20may%20verify.&descSize=15&descAlignY=74" alt="" width="100%"/>
</p>

# The KP26 Wizard

*Licence: CC BY-NC-ND 4.0, or a commercial licence. Author: KEYUR SHAILESHKUMAR PATEL, KP26 Research Lab (independent), ORCID 0009-0008-5261-043X.
Conducted independently; not an official Brunel University London project.*

![dependencies](https://img.shields.io/badge/dependencies-0-brightgreen)
![python](https://img.shields.io/badge/python-3.10%2B-blue)
![AI](https://img.shields.io/badge/AI-optional%3A%20none%20%C2%B7%20Claude%20%C2%B7%20Ollama-6c5ce7)
![freeze](https://img.shields.io/badge/freeze%20%26%20hashes-never%20written%20by%20AI-257de0)
![uploads](https://img.shields.io/badge/uploads-private%20or%20draft%20only-f47230)
![tests](https://img.shields.io/badge/wizard%20tests-136%2C%20no%20network-brightgreen)

| 🧭 Jump to | |
|---|---|
| [Quick start](#-quick-start-no-ai-needed) | [Commands](#-commands) |
| [Choosing an AI model](#-choosing-an-ai-model-or-none) | [The three traps](#-the-three-traps-and-how-the-code-avoids-them) |
| [The self-healing loop](#-the-self-healing-loop) | [The knowledge base](#-the-knowledge-base) |
| [Publishing](#-publishing) | [Honest limits](#-honest-limits) |

The Wizard is an optional layer on top of `kp26kit`. It sets a project up, tells you what is missing, can let
an AI model draft code for you, and walks you through publishing on GitHub, OSF, Zenodo and ORCID. It uses only
Python's standard library, so `kp26kit` still has **zero dependencies**.

**One rule shapes all of it: an AI model may draft; only the kp26kit core may verify.**

<p align="center"><img src="img/wizard.svg" alt="A person gives an idea to the Wizard; an optional AI model drafts; a write guard keeps drafts away from locks and hashes; the kp26kit core verifies; publishing waits for the person's click" width="100%"/></p>

```mermaid
flowchart LR
    P["🧑 Person<br/>idea, plan, every confirmation"]:::b
    W["🧙 Wizard<br/>init · otla · ask · advise · build · audit · publish"]:::c
    A["🤖 AI model (optional)<br/>Claude API or local Ollama<br/>drafts only"]:::d
    G["🛡️ Write guard + fixed rules<br/>only src/ tests/ report/"]:::c
    K["🔒 kp26kit core (no AI, no network)<br/>seeds · freeze · hashing · numcheck · report"]:::a
    O["🌍 GitHub · OSF · Zenodo · ORCID<br/>private or draft until you click"]:::b
    P --> W
    W <--> A
    A -- "text" --> G
    G -- "saved code" --> K
    W --> K
    K -- "MATCHES_FREEZE, VERIFIED" --> W
    W -- "after you type the service name" --> O
    classDef a fill:#257de0,color:#fff,stroke:#257de0
    classDef b fill:#6c5ce7,color:#fff,stroke:#6c5ce7
    classDef c fill:#f47230,color:#fff,stroke:#f47230
    classDef d fill:#636e72,color:#fff,stroke:#636e72
```

## ⚡ Quick start (no AI needed)

```bash
pip install "git+https://github.com/keyur140/kp26-method"
python -m kp26kit wizard init my-study --name "My study" --domain forecasting
cd my-study
python -m kp26kit wizard advise                 # what is missing and what to do next; changes nothing
python -m unittest discover -s tests            # known-answer, null and same-seed checks
python src/main.py                              # a practice run (EXPLORATORY, results/dev/)
python -m kp26kit wizard lock                   # freeze PLAN.md, study.yaml, src/ and tests/
python src/main.py --confirmatory               # the real run; refuses if anything frozen changed
python -m kp26kit render report/REPORT.template.md results/facts.json results/REPORT.md
python -m kp26kit sums .
python -m kp26kit wizard publish                # checks, then prepares publish/ and the steps
```

## 🧰 Commands

| Command | What it does | Uses AI? |
|---|---|---|
| `wizard init [DIR] --name N --domain D` | Lays out the project: PLAN.md, study.yaml, working `src/main.py`, fixed proof-first tests, report template, the three logs, CITATION.cff, .zenodo.json, .gitignore, `env/ENVIRONMENT.json`. Never overwrites a file. Domains: `ai`, `forecasting`, `education`, `community`, `software`, `other`. | No |
| `wizard otla "PROBLEM" [DIR]` | A community count-and-cost project. See [`OTLA.md`](OTLA.md). | Optional (ideas page) |
| `wizard ask "QUESTION"` | Searches the knowledge base and shows the best passages with their sources. With a model, it answers from those passages. | Optional |
| `wizard advise [--ai] [--strict] [--board]` | Read-only health check against the six habits: freeze status, checksums, seeds, report numbers, tests, logs, secrets, ORCID. Gives a next step for each finding. `--ai` adds a plain-language summary. `--board` groups the same findings into six advisory seats and adds the questions each seat always asks. | Optional |
| `wizard build "IDEA" [--run]` | The model drafts `src/main.py` and one test file; fixed rules screen it; tests run; failures go back for up to three fixes. | Yes |
| `wizard audit FILE` | Fixed safety rules on a code file, plus a model review if configured. | Optional |
| `wizard lock [--date D]` | Freezes plan and code with `kp26kit.freeze`. Refuses a second freeze. | Never |
| `wizard publish [--service S] [--upload S] [--sandbox]` | Preflight, then `publish/` (zip, SHA-256, OSF text, Zenodo metadata, steps). Uploads only when asked. | Never |
| `wizard config [--provider P]` | Writes a starter `wizard_config.json` (no key inside) and git-ignores it. | No |
| `wizard runs` | Reads the AI log (`logs/WIZARD_LOG.jsonl`) and reports what changed between calls (model, provider, instructions, settings, kp26kit version) and whether the log is intact (chained lines, saved prompts and answers). Reads only. | Never |
| `wizard check` | The health check as a yes or no: exit code 1 if anything is a FAIL. Reads only. | Never |
| `wizard hook [--install] [--remove]` | Installs or removes a git pre-commit hook that runs `wizard check`. Never replaces a hook it did not write. | Never |
| `wizard wisdom [--seed N] [--about WORD]` | One saying from the author's books, quoted word for word with its source. The default is the saying of the day (the date is the seed). | Never |

`python -m kp26kit wizard "an idea in plain words"` is short for `wizard build`.

## 🪑 The advisory board, the run log and the commit check (new in 1.2.2)

**The board.** `wizard advise --board` seats the findings of the health check: Hypothesis, Methods, Integrity, Publishing, Safety and ethics, and a Devil's advocate who only asks questions. A seat cannot add a finding. Each one shows what the automatic checks found in its area and then the questions a reviewer in that seat always asks, marked `?`. Those questions are for you: no program can answer them, and none here pretends to.

**The run log.** Every AI call is written to `logs/WIZARD_LOG.jsonl` by the Wizard, never by the model: provider, model, the SHA-256 of the instructions and of the whole prompt, settings, kp26kit version, and the SHA-256 of the answer. From 1.2.2 each line also holds `prev`, the SHA-256 of the line before it. `wizard runs` reads the log and reports two things. *Changes*: the model, instructions or settings differ from the previous call, which is how "silent model drift" becomes visible. *Problems*: a broken chain, or a saved prompt or answer that no longer has the fingerprint the log recorded. The log is only as safe as its own fingerprint, so keep it in git and in `SHA256SUMS.txt`.

**The commit check.** `wizard hook --install` writes one small file, `.git/hooks/pre-commit`, that runs `wizard check` before every commit and stops the commit if the health check has a FAIL: a broken freeze, a file that no longer matches its fingerprint, a hand-edited number, a secret, no tests. It is the only thing the Wizard ever writes inside `.git`, it happens only when you ask, and it refuses to replace a hook it did not write. Git lets anyone skip a hook with `git commit --no-verify`, so this is a reminder for an honest person, not a lock.

**Wisdom.** `wizard wisdom` prints one saying from *Wisdom for Living True* or *Sanatana Dharma: The Eternal Path*, with the attribution the book gives. Nothing is generated or paraphrased; a test checks every saying against the book text. It is there for the moment a result fails and you need a steady mind more than a stack trace.

## 🤖 Choosing an AI model (or none)

```bash
python -m kp26kit wizard config --provider claude      # or: ollama, none
export ANTHROPIC_API_KEY=...                            # the key lives in the environment, not in a file
```

There are two settings files, with two levels of trust:

| File | Whose | May set |
|---|---|---|
| `<project>/wizard_config.json` | The project's. A project can come from anyone. | `provider`, `model`, `effort`, `fallbacks`, `max_tokens`, `timeout`, `local_model`, `local_seed`, and `"redact": true` |
| `~/.kp26kit/wizard_config.json` | Yours. | Everything above, plus `api_url`, `api_key_env`, `local_url`, and `"redact": false` |

A project's file can therefore never choose where your API key is sent, which environment variable it is read
from, or switch redaction off. Such lines are ignored, and the Wizard prints each one it ignored.

A project's `wizard_config.json`:

```json
{
  "provider": "claude",
  "model": "claude-opus-5-5",
  "effort": "medium",
  "local_model": "llama3.1:8b"
}
```

| Provider | Where text goes | Notes |
|---|---|---|
| `none` (default) | Nowhere | Manual, template-driven mode. Every command still works except the drafting in `build`. |
| `ollama` | Your own machine | Temperature 0, top_k 1, fixed seed, as in MEWS. Use this for anything private. If your own settings point `local_url` at another computer, it is treated as a cloud call. |
| `claude` | Anthropic's cloud | The Messages API over HTTPS with `urllib`. Before each call you see the warning, the exact address, and the start of the redacted text, and you are asked. Redirects are refused. |

For Claude, requests also ask the service to route to a fallback model if the first one declines
(`"fallbacks": "default"`, a beta feature of the API). If your account rejects that with an HTTP 400, add
`"fallbacks": null` to the config. Depth of reasoning is set with `"effort"` (`low`, `medium`, `high`, `xhigh`, `max`).
The Claude connection is tested here against a stand-in, not the live service.

The config file is added to `.gitignore`. A key written in a project's file is ignored, and `advise` reports it as
a failure; a key in your own file under `~/.kp26kit/` works but is discouraged. `publish` refuses while any file in
the project contains something that looks like a key. If the Wizard is used as a library and no `confirm` function
is given, cloud calls are refused: no confirmation, no call.

## 🚨 The three traps, and how the code avoids them

### 🔒 Trap 1: blind trust (the AI must not touch the truth engine)

- AI output is saved only through `guard.safe_write()`, and only under `src/`, `tests/`, `report/` or `notebooks/`.
  It refuses `freeze/`, `FREEZE.json`, `LOCK.json`, `SHA256SUMS*`, `.git/`, `.github/`, `publish/`,
  `wizard_config.json`, the Wizard's log, and any path that leaves the project.
- `guard.rule_audit()` reads the code with fixed rules. Code that writes to a lock or checksum file, calls
  `freeze()` or `write_sums()`, runs shell commands, runs text as code or deletes files is **refused and not saved**.
  Network use, paths outside the project, typed seeds, unseeded randomness and clock use are warnings. The code is
  also read as a syntax tree, which catches renamed imports (`import subprocess as sp`), `from os import system`,
  computed `getattr`, `importlib`, `ctypes` and `pickle`. Code that does not parse is refused.
- In `build`, the model may write exactly two files: `src/main.py`, and `tests/test_wizard_idea.py` in the first
  round only. `tests/test_known_answer.py` is fixed. In fix rounds the tests are locked, so a model cannot pass
  by weakening them.
- You are asked before any AI-written code runs. It then runs without your API keys and tokens in its environment,
  with a time limit. That lowers the damage a bad draft can do; it is not a sandbox. `build` refuses to touch a
  frozen project.
- The core modules never import the Wizard or the network. A test checks this.

### 📣 Trap 2: silent failure (never fake a success)

If the model is not configured, has no key, cannot be reached, is rate-limited (429) or overloaded (529),
declines, is cut off or answers with nothing, you see:

```
[WIZARD ERROR: LLM unreachable. Falling back to local manual mode.]
  reason: HTTP 529: the AI service is overloaded; try again later
```

followed by the manual steps. `build` ends with a line such as
`RESULT: mode=ai, rounds=2, tests=passed, verified=yes`. `verified` is `yes` only when AI-written code was saved
**and** its tests ran **and** passed. Code that was saved but not run is reported as not verified. Zero tests
is not a pass.

### 🕵️ Trap 3: the data leak

- Before a cloud call the Wizard prints a warning and asks. With no terminal to ask in, the answer is no.
- Cloud prompts are screened: e-mail addresses, phone numbers, long ID numbers, card numbers, IP addresses and
  API keys are replaced with placeholders, and the count of each is logged.
- **Honest limit:** this is a pattern screen, not encryption. A model must read what it is sent, so nothing sent
  to it can be encrypted from it, and names or free-text stories are not reliably caught. Do not paste raw,
  sensitive data. For private material, use `ollama`.
- `advise` sends the model only the list of findings, never project files.

## 🔄 The self-healing loop

```mermaid
flowchart TB
    I["idea + PLAN.md + best knowledge passages"] --> M["model drafts src/main.py"]
    M --> R{"fixed rules"}
    R -- "BLOCK" --> X["not saved; reason sent back"] --> M
    R -- "ok" --> S["safe_write (hash by the core)"]
    S --> Q{"you allow running it?"}
    Q -- "no" --> N["saved, NOT verified"]
    Q -- "yes" --> T{"tests"}
    T -- "pass" --> OK["verified = yes<br/>now read it, audit it, lock it"]
    T -- "fail (up to 3 fixes)" --> M
    T -- "still failing" --> F["verified = NO; original kept in wizard_drafts/"]
    classDef a fill:#257de0,color:#fff,stroke:#257de0
    classDef b fill:#6c5ce7,color:#fff,stroke:#6c5ce7
    classDef c fill:#f47230,color:#fff,stroke:#f47230
    classDef d fill:#636e72,color:#fff,stroke:#636e72
    classDef e fill:#d63031,color:#fff,stroke:#d63031
    classDef g fill:#00b894,color:#fff,stroke:#00b894
    class I b
    class M d
    class R,Q,T c
    class S a
    class OK g
    class X,N,F e
```

Every round is appended to `logs/WIZARD_LOG.jsonl`: the round, provider and model, the SHA-256 of the exact
prompt and of the answer, the SHA-256 of each file saved, what was redacted, and the test outcome. The full
prompt and answer are kept in `logs/wizard/`. Keep the log in the repository and say in your report that a model
drafted code.

**Passing tests means the code runs and meets its own checks. It does not mean the idea is right.** Read the
code before you freeze it.

## 📚 The knowledge base

`wizard ask` searches Markdown and text files with BM25 keyword ranking, offline and deterministically:

1. cards shipped with kp26kit (`src/kp26kit/wizard/knowledge/`): the method, seeds, checklist, publishing,
   ethics, Otla, the Wizard's own rules, and practices from MEWS, Vidya Open and the Regional Opportunity Finder;
2. the author's three books in full (`knowledge/books/`): *Wisdom for Living True*, *Sanatana Dharma: The Eternal
   Path* and *The Universal Ethical Charter for Artificial Intelligence*;
3. your project's own `knowledge/` folder;
4. `~/.kp26kit/knowledge/`, which is private to your machine.

The same passages are put into AI prompts so that the model answers from the lab's texts and names its source.
Keyword search finds passages that share words with the question; it does not understand meaning, so try the
words the text would use.

## 🌍 Publishing

`wizard publish` never uploads by itself. It runs a preflight (frozen and matching, checksums verified, nothing
left to fix in `advise`), then writes `publish/`:

- `<name>-v<version>.zip`, byte-reproducible, and its `.sha256`;
- `OSF_REGISTRATION.md`, with the lock's Merkle root, the package SHA-256 and the seeds filled in;
- `zenodo_metadata.json`;
- `PUBLISHING_STEPS.md`: how to connect each service, and in which order.

| Service | `--upload` does | What stays your click |
|---|---|---|
| GitHub (`GITHUB_TOKEN`) | Creates an empty **private** repository and prints the git commands | Pushing, and making it public |
| OSF (`OSF_TOKEN`) | Creates a **private** project, uploads the zip and `.sha256` | The registration, which is permanent |
| Zenodo (`ZENODO_TOKEN`, or `--sandbox` with `ZENODO_SANDBOX_TOKEN`) | Creates a **draft** deposit with files and metadata | Pressing Publish: a DOI is permanent |
| ORCID | Checks the iD's check character and where it is written in the project | Linking DataCite in ORCID so DOIs arrive by themselves |

```mermaid
flowchart LR
    PF["🩺 preflight<br/>frozen · verified · no secrets"]:::c --> KIT["📦 publish/<br/>zip + SHA-256 · OSF text<br/>Zenodo metadata · steps"]:::a
    KIT --> GH["🐙 GitHub<br/>private repo"]:::b
    KIT --> OSF["📜 OSF<br/>private project"]:::b
    KIT --> ZEN["🏛️ Zenodo<br/>draft deposit"]:::b
    KIT --> ORC["🆔 ORCID<br/>iD checked"]:::b
    GH --> YOU["✋ your click:<br/>make public · register · Publish"]:::g
    OSF --> YOU
    ZEN --> YOU
    ORC --> YOU
    classDef a fill:#257de0,color:#fff,stroke:#257de0
    classDef b fill:#6c5ce7,color:#fff,stroke:#6c5ce7
    classDef c fill:#f47230,color:#fff,stroke:#f47230
    classDef g fill:#00b894,color:#fff,stroke:#00b894
```

An upload needs three things: a passing preflight, a token in an environment variable (never read from a file),
and you typing the service's name when asked. `python -m kp26kit wizard publish --service zenodo` prints the
connection steps for one service.

The API calls follow each service's published REST interface as of December 2026 and are tested here against
stand-ins, not against the live services. Try Zenodo's sandbox first, and tell us if a service has changed.

## ⚖️ Honest limits

- The Wizard makes the method easier to follow. It does not make a study correct, important or ethical.
- The fixed rules and the write guard are screens for plain mistakes, not a sandbox. Run AI-written code only
  where it can do no harm.
- The redaction screen misses names and free text. The preview before each cloud call shows what will be sent.
- Security rules, their tests and the remaining gaps are in [`SECURITY.md`](../SECURITY.md).
- The self-healing loop can produce code that passes its tests and is still wrong.
- The publishing calls have not been exercised against the live services from this repository.
- No one outside the lab has yet used the Wizard end to end. Reports of what breaks are welcome in the issues.

The full, numbered list is in [`ISSUES.md`](../ISSUES.md).
