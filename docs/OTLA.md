<p align="center">
  <img src="https://capsule-render.vercel.app/api?type=waving&color=0:257DE0,50:6C5CE7,100:F47230&height=150&section=header&text=The%20Otla&fontColor=ffffff&fontSize=44&desc=Problems%20found%20by%20ordinary%20people%2C%20turned%20into%20checked%20projects&descSize=15&descAlignY=74" alt="" width="100%"/>
</p>

# The Otla: problems found by ordinary people

*Licence: CC BY-NC-ND 4.0, or a commercial licence. Author: KEYUR SHAILESHKUMAR PATEL, KP26 Research Lab (independent), ORCID 0009-0008-5261-043X.
Conducted independently; not an official Brunel University London project.*

> The KP26 Lab believes that the best solutions often start with ordinary people. The Otla module takes a raw
> human problem, like feeding stray dogs or counting a local resource, and turns it into a small, verified,
> open project that the people who raised it can actually carry out.

![otla](https://img.shields.io/badge/%F0%9F%AA%91%20otla-the%20village%20platform-00b894)
![people first](https://img.shields.io/badge/people-asked%20first-6c5ce7)
![numbers](https://img.shields.io/badge/numbers-counted%2C%20not%20guessed-257de0)
![privacy](https://img.shields.io/badge/no%20names%20%C2%B7%20no%20faces%20%C2%B7%20no%20addresses-f47230)

<p align="center"><img src="img/otla.svg" alt="Neighbours on the otla, the platform in front of a Gujarati house, talking through a problem: the dogs near the market are hungry" width="100%"/></p>

## 🪑 What an otla is

In Gujarat, the *otla* (ઓટલો) is the raised platform in front of the house. In the evening the elders sit
there, neighbours stop by, tea is poured, and the street's problems get talked through: whose well is dry, why
the bus stopped coming, what to do about the dogs near the market. It is where practical, unrecorded wisdom
lives: mothers, farmers, traders, grandparents.

Most research starts from a literature gap. The Otla department of KP26 Research Lab starts from the other end:
**a problem somebody noticed on their own street, in their own words.** The method's job is to make sure that
what comes out is honest and checkable, so that good intentions do not turn into confident guesses.

## 🎯 What this is, and what it is not

| It is | It is not |
|---|---|
| A way to turn one noticed problem into one small project with a plan, a count, a cost and a pilot | A machine that solves social problems from a prompt |
| A template that forces the hard questions early: who was asked, who could be harmed | A replacement for asking the people affected, or for local experts (a vet, a teacher, a ward officer) |
| Counts and costs computed by code from things people measured and prices people checked | Statistics, populations or success rates supplied by an AI model |
| A public record of what was tried, including a pilot that did not work | A recording device: no conversation is recorded, and no names, faces or home locations are stored |

**Automated research easily becomes automated garbage.** If a model invents a solution and it is published
without checking, the people it was meant to help are the ones harmed. So the split of work is fixed:

| Who | Does what |
|---|---|
| 🧑 A person | Brings the problem and talks to the people affected |
| 🤖 An AI model (optional) | Brainstorms *ideas*, each labelled as an idea, with no numbers |
| 🔒 The kp26kit core | Freezes the plan, derives the seeds, fingerprints the files, checks every number |
| 🏘️ The community | Decides what happens next |

## 🛠️ How it works

```mermaid
flowchart LR
    L["👂 Listen<br/>the problem in<br/>their own words"]:::b --> A["🙋 Ask<br/>the people<br/>affected"]:::b
    A --> C["🔢 Count<br/>same route, same time,<br/>two counters, three walks"]:::c
    C --> M["💰 Cost<br/>checked prices,<br/>code multiplies"]:::c
    M --> H["🛡️ Harm check<br/>who could be hurt?"]:::e
    H --> F["🧊 Freeze<br/>plan before<br/>the real count"]:::a
    F --> P["🌱 Pilot<br/>small, short,<br/>written pass rule"]:::g
    P --> R["📢 Report<br/>everything, also<br/>what failed"]:::a
    classDef a fill:#257de0,color:#fff,stroke:#257de0
    classDef b fill:#6c5ce7,color:#fff,stroke:#6c5ce7
    classDef c fill:#f47230,color:#fff,stroke:#f47230
    classDef e fill:#d63031,color:#fff,stroke:#d63031
    classDef g fill:#00b894,color:#fff,stroke:#00b894
```

```
python -m kp26kit wizard otla "I see hungry stray dogs near the market and want to help" dogs --place "my town"
```

This creates a project folder with:

- **`PLAN.md`**, which opens with *The people*: the problem in the words of the person who raised it, who is
  affected, who was asked and what they said, who could be harmed, and who decides what happens with the results.
- **`COUNTING.md`**: how to count so that two people get the same answer (fixed areas, same route and time, two
  counters, at least three walks, report the range).
- **`src/main.py`**: reads `data/raw/counts.csv` and `data/raw/costs.json`, and computes the middle count, the
  lowest and highest, and what a response would cost per day and in total. A known-answer check (a case worked
  by hand) and a null check (zero counts give zero cost) must pass first.
- **`report/REPORT.template.md`**: a report whose every number is a placeholder filled in by code.
- The three public logs, a citation file, and everything else a KP26 project has.

Then the usual path: `wizard advise` (what is missing), `wizard lock` (freeze the plan before the real count),
`python src/main.py --confirmatory`, `wizard publish`.

With an AI model configured, the Wizard also writes `report/OTLA_IDEAS.md`. Its first line is
*"UNVERIFIED brainstorming by an AI model"*, and the model is instructed to state no statistic, cost, price
or population number. With no model, nothing is lost: the project is the same, and the page is simply absent.

## 🐕 A worked example: the stray dogs

Someone types: *"I see about twenty stray dogs suffering in my town. I want to count them, track their health
and build feeding points."*

1. **Listen.** The plan records that sentence unchanged. It does not become "solve the stray dog problem".
2. **Ask.** Before any feeding: shopkeepers near the market, the families on the lanes, the municipal office,
   and a vet or animal welfare group, who will know whether feeding should go together with vaccination and
   sterilisation. Some neighbours may be afraid of dogs. Their answers go in the plan.
3. **Count.** Four named areas, the same route at the same early hour, two people counting separately, three
   mornings. Twelve rows in `counts.csv`.
4. **Cost.** Someone checks the price of food at a real shop and writes the date in `DECISIONS.md`. The code
   multiplies. Nobody guesses a total.
5. **Check for harm.** No photographs of people, no house numbers. Where will feeding points sit so that they
   do not draw dogs toward a school gate or a road?
6. **Freeze.** `wizard lock` fingerprints the plan and code before the real count. The master seed is that date.
7. **Run and report.** The report says: across four areas the middle count was so many, between a lowest and a
   highest; a month of feeding would cost this much. Then a four-week pilot with a written rule for what
   counts as working, and the result is published whether it worked or not.

A teenager in a small town, a teacher tracking attendance, a farmer comparing two seed lots: the same seven
steps apply.

## 📏 Rules the Otla module will not bend

1. **The people affected are asked first**, and can say no.
2. **No personal data**: no names, faces, phone numbers, house numbers or exact home locations. Children's data
   needs a parent's or guardian's consent.
3. **Counted, not guessed.** Every number in a report comes from code reading what people measured.
4. **Ideas are labelled as ideas.** AI output is brainstorming until someone checks it.
5. **Harm is thought about before the start**, in writing.
6. **Everything is reported**, including "we tried and it did not work".
7. **The community decides.** A verified cost is information for the people who live there, not an instruction.

## 🔭 Where this is going (not built yet)

- A phone-friendly form for `counts.csv`, working offline, in Gujarati and Hindi as well as English.
- A shared, open list of Otla projects, so that one town's method can be reused by another.
- Review by people who run community and animal-welfare projects. Until that happens, treat the templates as a
  careful starting point and not as expert guidance.

The reasoning behind the rules is in the author's three books, which ship with the Wizard's knowledge base:
`python -m kp26kit wizard ask "protect those who cannot protect themselves"`.
