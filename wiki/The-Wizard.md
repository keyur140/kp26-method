# The Wizard

The Wizard is an optional guide on top of `kp26kit`: it sets up a project, tells you what is missing, can let an AI model draft code, and walks you through GitHub, OSF, Zenodo and ORCID. It uses only the Python standard library.

**The rule:** an AI model may draft; only the kp26kit core may verify. AI output can never write a lock or checksum file.

```bash
python -m kp26kit wizard init my-study --name "My study" --domain forecasting
python -m kp26kit wizard advise          # read-only: what is missing, what to do next
python -m kp26kit wizard ask "how do I derive seeds"
python -m kp26kit wizard otla "hungry stray dogs near the market"   # a community count-and-cost project
python -m kp26kit wizard build "predict next month's price"         # needs an AI model; asks before running code
python -m kp26kit wizard lock            # freeze plan and code (no AI)
python -m kp26kit wizard publish         # check, prepare publish/, show the steps; uploads only when asked
```

| If... | Then |
|---|---|
| no AI is configured | every command works in manual mode and says so |
| the AI cannot be reached | `[WIZARD ERROR: LLM unreachable. Falling back to local manual mode.]` and the manual steps |
| you use a cloud model | a warning first; e-mails, phone numbers, ID numbers and keys are removed from the prompt |
| you want privacy | use a local model through Ollama |

Full guide: [`docs/WIZARD.md`](https://github.com/keyur140/kp26-method/blob/main/docs/WIZARD.md). Community projects: [`docs/OTLA.md`](https://github.com/keyur140/kp26-method/blob/main/docs/OTLA.md).
