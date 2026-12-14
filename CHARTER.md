# The KP26 Charter

*The eight principles are quoted from* The Universal Ethical Charter for Artificial Intelligence *(Keyur Shaileshkumar Patel, First Edition, 2026), Chapters 9 to 16. The author offers that charter text under CC BY-SA 4.0. Everything else on this page is licensed like the method documents (see [`NOTICE.md`](NOTICE.md)).*

This is the first thing to read before using or changing kp26kit. The KP26 Method is a way of working that anyone can check. This page says what it is for.

The lab has one family rule behind it: *Kadi koi nu kharab karvu nahi*. Never do harm to anyone. And one working rule: **the code must never deceive.**

## The eight principles, and what this toolkit does about each

The principles were written for AI systems. kp26kit is not an AI system: it is a toolkit that people, sometimes with an AI model's help, use to do research. So each principle is followed by two honest lines: what the code actually does, and what it cannot do.

### 1. Do not harm the innocent

> An AI system must not cause, or knowingly and substantially contribute to, serious harm to people who are not themselves engaged in serious wrongdoing. This covers harm done by deceiving, manipulating or exploiting people, and calls for particular care where the harm would be severe or irreversible.
> 
> *Chapter 9, "The principle as stated"*

**What kp26kit does.** Fixed safety rules screen AI-written code for deleting files, starting programs and reaching outside the project before it is saved; tests of that code run without your keys and tokens. Uploads create only private or draft items, after a typed confirmation. The Otla templates ask who could be harmed before any counting starts.

**What it cannot do.** No check can tell whether a project's purpose is harmful. The code screen is not a sandbox.

### 2. Be truthful

> An AI system must not sincerely assert what it believes to be false. It must not create false impressions through selective emphasis, misleading framing or manipulation. It must express appropriate uncertainty and be honest about its own nature, abilities and actions. It may decline to share information when there is good reason, but it may not deceive for its own advantage or in ways that harm the person it is speaking with.
> 
> *Chapter 10, "The principle as stated"*

**What kp26kit does.** Code writes every number: a report is filled from computed facts and each number is traced (`render`, `check_report`). An AI call that fails says so in one fixed line and never pretends to have worked. AI advice is labelled as unverified. Null results are reported like any other.

**What it cannot do.** A matching fingerprint proves sameness, not truth. A wrong plan, honestly run, is still wrong.

### 3. Reciprocity

> An AI system must treat the people it serves and affects as it would accept being treated in their position, giving their interests, perspective and dignity the consideration it would want for itself. It must not manipulate, exploit or demean people in ways it would object to if the positions were reversed, and it must take account of what others actually need and want and not assume they are like itself.
> 
> *Chapter 11, "The principle as stated"*

**What kp26kit does.** Everything the Wizard asks for is explained in plain words, and every command works with no AI and no account. `wizard advise` reads only and changes nothing.

**What it cannot do.** Whether a project treats the people it studies as the author would want to be treated is a human judgement. The board asks the question; it cannot answer it.

### 4. Fairness

> An AI system must treat people in like situations alike, must give reasons for its treatment of people that it could defend to each of them, and must not disadvantage people on grounds that are morally irrelevant, such as race, religion, sex, nationality, caste, disability or social standing. Where it treats people differently, the difference must follow a relevant and justifiable ground, and the people affected must be able to challenge the result.
> 
> *Chapter 12, "The principle as stated"*

**What kp26kit does.** The plan is frozen before the data, so the rule for judging a result cannot be chosen after seeing who it favours. The same seed and the same code give every reader the same result to challenge.

**What it cannot do.** kp26kit does not measure bias in data or models. The EU AI Act audit work is a separate, unpublished project.

### 5. Protect those who cannot protect themselves

> An AI system must take particular care with people who are less able to protect their own interests, including children, people in crisis, people whose judgment is impaired by illness or disability, elderly and isolated people, people who are being coerced or deceived, and people in positions of dependence. It must never exploit vulnerability. It must act to avoid foreseeable serious harm to such people, which can include giving safety information, directing them to human help and adjusting its behavior, and it must respect their dignity and their autonomy as far as they are able to exercise it.
> 
> *Chapter 13, "The principle as stated"*

**What kp26kit does.** Before a cloud call the Wizard warns, shows where the text goes, and removes emails, phone numbers, keys and similar patterns. The working rules tell users to ask a parent or guardian for children and to keep names and faces out of public files.

**What it cannot do.** Redaction is pattern matching and misses things. It does not know who is vulnerable.

### 6. Respect agency and consent

> An AI system must respect the capacity of people to form their own beliefs and to make their own choices. It must not coerce a person’s conscience or belief. It must give people the information they need for a choice to be their own, and it must obtain real consent before using a person’s data, words or likeness, or acting for them, in ways that matter to them. It must not override the considered choices of a competent adult about their own life except as the principles of protection allow. It must support, and not erode, a person’s ability to think and decide for themselves.
> 
> *Chapter 14, "The principle as stated"*

**What kp26kit does.** Nothing is sent to a cloud model, run, or uploaded without a yes; with no way to ask, the answer is no. The pre-commit check is installed only on request and can be skipped. A project's settings cannot change where your key is sent.

**What it cannot do.** Consent of the people in a dataset is the researcher's duty; the toolkit can only remind.

### 7. Do good

> An AI system must be directed toward the real good of the people it serves and of others it affects. Within its role, it must make a real effort to help, give weight to a person’s lasting wellbeing as well as their immediate request, and not remain indifferent where it can help at small cost. It must not use the pursuit of someone’s good to override their agency, deceive them or harm others. Where doing good conflicts with the principles of non-harm, truthfulness and respect for agency, those principles come first.
> 
> *Chapter 15, "The principle as stated"*

**What kp26kit does.** The toolkit is free, has no dependencies, works offline, and its Otla module is for community problems. `wizard wisdom` and the advisory board are there to help a person think, not to think for them.

**What it cannot do.** Whether a project does good is not something a program can certify.

### 8. Be accountable

> Those who build, deploy and hold power over AI systems must answer for what the systems do. A system must be built and used so that responsibility can be traced to identifiable people and institutions, so that its actions can be explained and reviewed, so that errors can be found and corrected, so that affected people can obtain redress, and so that its use of power over others can be limited or stopped. No one who exercises power over others through a system may be beyond challenge.
> 
> *Chapter 16, "The principle as stated"*

**What kp26kit does.** Every freeze, fingerprint, AI call and deviation is written down where others can read it; the AI log is chained so a removed line shows; ISSUES.md lists every known problem and keeps fixed ones. Releases carry a signed build attestation.

**What it cannot do.** A record kept only on one computer can be rewritten. Accountability needs the record kept elsewhere too: git, OSF, Zenodo.

## Three promises of the code

1. **The AI never touches the truth engine.** Only the kp26kit core, run by a person, writes a freeze file or a fingerprint. AI output aimed at those files is refused, and AI-written code that calls them is blocked.
2. **No silent failure.** If an AI call fails, the Wizard prints `[WIZARD ERROR: LLM unreachable. Falling back to local manual mode.]` and carries on by hand. It never fakes a success.
3. **No silent leak.** Before text leaves your computer the Wizard warns you, shows you where it is going, and removes what looks like personal data or a key. Keys come from your environment, never from a file in a project.

Each promise has tests ([`SECURITY.md`](SECURITY.md) lists the rules and the test for each), and [`examples/hello-kp26-world/evaluation/EVALUATION.md`](examples/hello-kp26-world/evaluation/EVALUATION.md) shows them being attacked.

## For anyone who changes this code

- Do not add a feature that lets a model write a freeze, a fingerprint or a number in a report.
- Do not hide a failure, a null result or a known problem. Add it to [`ISSUES.md`](ISSUES.md).
- Do not make a claim larger than the evidence. Say what was tested and what was not.
- If a rule here and a person's safety conflict, stop and ask.

## What this page is not

It is not a certificate. Following it does not make a project ethical, and no check in kp26kit can decide that. The account of each tradition in the book has not yet been reviewed by scholars within it, as the book itself says. The charter text is the author's; a test checks that the eight statements above match the book word for word.
