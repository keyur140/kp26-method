# 🧙 The Wizard

**An AI model may draft. Only the kp26kit core may verify.**

The Wizard is an optional guide on top of `kp26kit`. It sets a project up, tells you what is missing, can let an AI model draft code, and walks you through GitHub, OSF, Zenodo and ORCID. It uses only the Python standard library, so `kp26kit` still has **zero dependencies**. New in v1.2.0, hardened in v1.2.1.

![The KP26 Wizard: you, the Wizard, an optional AI model, the write guard, the kp26kit core and the world](https://raw.githubusercontent.com/keyur140/kp26-method/main/docs/img/wizard.svg)

```mermaid
flowchart LR
    I["💡 Idea"]:::b --> INIT["🧙 init / otla"]:::c --> ADV["🩺 advise"]:::c --> BUILD["🤖 build"]:::d
    BUILD --> GUARD{"🛡️ write guard"}:::c
    GUARD -- "allowed" --> LOCK["🧊 lock"]:::a --> RUN["▶️ confirmatory run"]:::a --> PUB["🌍 publish"]:::b
    GUARD -- "touches a lock or hash" --> NO["⛔ refused"]:::e
    classDef a fill:#257de0,color:#fff,stroke:#257de0
    classDef b fill:#6c5ce7,color:#fff,stroke:#6c5ce7
    classDef c fill:#f47230,color:#fff,stroke:#f47230
    classDef d fill:#636e72,color:#fff,stroke:#636e72
    classDef e fill:#d63031,color:#fff,stroke:#d63031
```

## ⚡ Try it in two minutes (no AI needed)

```bash
pip install "git+https://github.com/keyur140/kp26-method"
python -m kp26kit wizard init my-study --name "My study" --domain forecasting
cd my-study
python -m kp26kit wizard advise                 # what is missing, what to do next; changes nothing
python -m unittest discover -s tests            # known-answer, null and same-seed checks
python -m kp26kit wizard lock                   # freeze plan and code
python -m kp26kit sums . && python -m kp26kit wizard publish
```

## 🧰 Commands

| | Command | What it does | AI? |
|---|---|---|---|
| 🏗️ | `wizard init` | Plan, settings, working code, fixed proof-first tests, logs, citation, environment capture. Never overwrites. | No |
| 🪑 | `wizard otla "PROBLEM"` | A community count-and-cost project. See [[The Otla]]. | Optional |
| 💬 | `wizard ask "QUESTION"` | Searches the knowledge base: the method, the cards and the author's three books. | Optional |
| 🩺 | `wizard advise` | Read-only health check against the six habits, with a next step for each finding. | Optional |
| 🤖 | `wizard build "IDEA"` | A model drafts `src/main.py`; fixed rules screen it; tests run; up to three fixes. | Yes |
| 🔍 | `wizard audit FILE` | Fixed safety rules, plus a model review if configured. | Optional |
| 🧊 | `wizard lock` | Freezes plan and code with the core. Refuses a second freeze. | Never |
| 🌍 | `wizard publish` | Preflight, package, OSF text, Zenodo metadata, guides. Uploads only when asked. | Never |
| ⚙️ | `wizard config` | Starter `wizard_config.json`, git-ignored, with no key inside. | No |
| 🪑 | `wizard advise --board` | The same health check, seated as an advisory board of six seats, with each seat's questions. | Optional |
| 📜 | `wizard runs` | The AI log: what changed between calls (model, instructions, settings) and whether the log is intact. | Never |
| ✅ | `wizard check` / `wizard hook --install` | The health check as a yes or no, and a git pre-commit hook that runs it. | Never |
| 🕉️ | `wizard wisdom` | One saying from the author's books, quoted word for word with its source. | Never |

## 🚨 The three traps

| Trap | What could go wrong | What the Wizard does |
|---|---|---|
| 🔒 **Blind trust** | The AI rewrites a lock or a hash and the check still "passes" | AI output is saved only under `src/`, `tests/`, `report/`. Fixed rules refuse code that writes lock or checksum files, runs shell commands or deletes files. Tests are locked during fix rounds. The core never imports the Wizard. |
| 📣 **Silent failure** | The model is down and the tool pretends it worked | `[WIZARD ERROR: LLM unreachable. Falling back to local manual mode.]` with the reason, then the manual steps. `verified=yes` only when tests ran and passed. |
| 🕵️ **Data leak** | Private data is pasted into a cloud prompt | A warning and a question before every cloud call. E-mails, phone numbers, ID numbers and keys are removed. A local model (Ollama) keeps everything on the machine. |

## 🤖 Which AI?

| Provider | Where text goes | Use it for |
|---|---|---|
| `none` (default) | Nowhere | Everything except AI drafting. Manual, template-driven mode. |
| `ollama` | Your own machine | Private material. Temperature 0, fixed seed. |
| `claude` | Anthropic's cloud | Strongest drafting. Key in the `ANTHROPIC_API_KEY` environment variable, never in a file. |

## 🌍 Publishing

```mermaid
flowchart LR
    PF["🩺 preflight"]:::c --> KIT["📦 publish/ kit"]:::a
    KIT --> GH["🐙 GitHub<br/>private repo"]:::b --> YOU["✋ your click"]:::g
    KIT --> OSF["📜 OSF<br/>private project"]:::b --> YOU
    KIT --> ZEN["🏛️ Zenodo<br/>draft deposit"]:::b --> YOU
    KIT --> ORC["🆔 ORCID<br/>iD checked"]:::b --> YOU
    classDef a fill:#257de0,color:#fff,stroke:#257de0
    classDef b fill:#6c5ce7,color:#fff,stroke:#6c5ce7
    classDef c fill:#f47230,color:#fff,stroke:#f47230
    classDef g fill:#00b894,color:#fff,stroke:#00b894
```

An upload needs a passing preflight, a token in an environment variable, and the service name typed by you. Making a repository public, registering on OSF and pressing Publish on Zenodo are permanent, so they stay your click. `python -m kp26kit wizard publish --service zenodo` prints the steps for one service.

## ⚖️ Honest limits

- The Wizard makes the method easier to follow. It does not make a study correct.
- The write guard, the fixed rules and the redaction are screens, not a sandbox or encryption.
- A project's `wizard_config.json` can pick the model but never where your key goes. Addresses and key settings are read only from your own `~/.kp26kit/wizard_config.json`. Before each cloud call you see the address and the redacted text. See [SECURITY.md](https://github.com/keyur140/kp26-method/blob/main/SECURITY.md).
- Passing tests means the code runs and meets its own checks, not that the idea is right. Read it before you freeze it.
- The AI and publishing calls are tested against stand-ins, not the live services.

📖 Full guide: [`docs/WIZARD.md`](https://github.com/keyur140/kp26-method/blob/main/docs/WIZARD.md)
