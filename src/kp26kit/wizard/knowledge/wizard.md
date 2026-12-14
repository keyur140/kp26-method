# What the Wizard may and may not do

## The rule

An AI model may draft. Only the kp26kit core may verify. The core (seeds, hashing, freeze, numcheck, report,
guards, web) never talks to a model or the network.

## Trap 1: blind trust

AI output is saved only through a write guard, and only under src/, tests/, report/ or notebooks/. The guard
refuses lock files, checksum files, the freeze folder, .git, CI workflows, the Wizard's own log and anything
outside the project. Fixed rules also read the code and refuse anything that writes to a freeze or checksum
file, runs shell commands, runs text as code or deletes files. The model never freezes, fingerprints or publishes.

## Trap 2: silent failure

If the model cannot be reached, is rate-limited, declines or answers with nothing, the Wizard prints
"[WIZARD ERROR: LLM unreachable. Falling back to local manual mode.]" with the reason, and gives the manual
steps. It never reports a success that did not happen. Code that was saved but not run is reported as not verified.

## Trap 3: the data leak

Before any cloud call the Wizard warns that text is leaving the machine. E-mail addresses, phone numbers, long
ID numbers, card numbers, IP addresses and keys are removed from cloud prompts. This is a pattern screen, not
encryption: names and free text are not reliably caught. For private data use a local model (Ollama).

## The self-healing loop and its limit

When tests fail, the end of the error goes back to the model, up to three times. In a fix round only
src/main.py may change; the tests are locked so the model cannot pass by weakening them. Passing tests show the
code runs and meets its own checks. They do not show that the idea is right. A person reads the code before
freezing it.

## The log

Every AI round is written to logs/WIZARD_LOG.jsonl with the SHA-256 of the prompt, the answer and each saved
file. The full prompt and answer are kept in logs/wizard/. Keep the log in the repository and say in the report
that an AI model drafted code.

## Security: who may decide what

A project's `wizard_config.json` may choose the provider and the model. It may not choose where your API key is
sent, which environment variable the key is read from, or switch redaction off: those are read only from your own
file, `~/.kp26kit/wizard_config.json`. Before every cloud call the Wizard shows the address and the start of the
redacted text and asks; with no way to ask, nothing is sent. File names in lock files, checksum files and release
manifests must stay inside the project: `..`, absolute paths and links that lead out are refused. Packages hold
real files only, never symbolic links, and are scanned for keys. AI-written code is screened and its tests run
without your keys in the environment, but that is not a sandbox: read the code, and run unread code in a
container. The full rules and their tests are in SECURITY.md.
