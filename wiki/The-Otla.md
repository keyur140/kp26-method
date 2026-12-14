# 🪑 The Otla

> The best solutions often start with ordinary people. The Otla module takes a raw human problem, like feeding stray dogs or counting a local resource, and turns it into a small, verified, open project.

In Gujarat, the *otla* (ઓટલો) is the raised platform in front of the house, where neighbours sit in the evening and work out the street's problems. The Otla department of KP26 Research Lab starts there: **a problem somebody noticed, in their own words.**

![Neighbours on the otla talking through a problem](https://raw.githubusercontent.com/keyur140/kp26-method/main/docs/img/otla.svg)

```bash
python -m kp26kit wizard otla "I see hungry stray dogs near the market and want to help" dogs --place "my town"
```

```mermaid
flowchart LR
    L["👂 Listen"]:::b --> A["🙋 Ask"]:::b --> C["🔢 Count"]:::c --> M["💰 Cost"]:::c --> H["🛡️ Harm check"]:::e --> F["🧊 Freeze"]:::a --> P["🌱 Pilot"]:::g --> R["📢 Report"]:::a
    classDef a fill:#257de0,color:#fff,stroke:#257de0
    classDef b fill:#6c5ce7,color:#fff,stroke:#6c5ce7
    classDef c fill:#f47230,color:#fff,stroke:#f47230
    classDef e fill:#d63031,color:#fff,stroke:#d63031
    classDef g fill:#00b894,color:#fff,stroke:#00b894
```

## What you get

| File | What it is for |
|---|---|
| 📝 `PLAN.md` | Opens with *The people*: the problem in their words, who is affected, who was asked, who could be harmed, who decides |
| 🔢 `COUNTING.md` | How to count so two people get the same answer |
| 🧮 `src/main.py` | Middle count with lowest and highest, and the cost per day and in total, computed from what people measured |
| ✅ `tests/` | A case worked by hand must come out right, and zero counts must give zero cost |
| 📄 `report/` | A report whose every number is filled in by code |

## Who does what

| Who | Does what |
|---|---|
| 🧑 A person | Brings the problem and talks to the people affected |
| 🤖 An AI model (optional) | Brainstorms ideas, labelled as ideas, with no numbers |
| 🔒 The kp26kit core | Freezes the plan, derives the seeds, fingerprints the files, checks every number |
| 🏘️ The community | Decides what happens next |

## 📏 Seven rules

1. The people affected are asked first, and can say no.
2. No names, faces, phone numbers, house numbers or exact home locations.
3. Counted, not guessed.
4. Ideas are labelled as ideas.
5. Harm is thought about before the start, in writing.
6. Everything is reported, including "we tried and it did not work".
7. The community decides.

**Automated research easily becomes automated garbage.** That is why the AI may only brainstorm, and the numbers come from code.

📖 Full text with the stray dog example: [`docs/OTLA.md`](https://github.com/keyur140/kp26-method/blob/main/docs/OTLA.md). The Wizard: [[The Wizard]].
