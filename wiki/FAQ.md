# FAQ

**Is this only for research?** No. The habits answer one question every project has: "can someone else check
this without trusting me?" See [[Levels]] for software, ML, data and offline apps.

**Do I have to register on OSF?** Only at Level 3 ([[Levels]]). Levels 1 and 2 already make a project checkable.

**Why is the master seed a date?** It is easy to read, unique to each study and written in the registration,
so nobody can quietly choose a lucky seed later.

**Why a separate development seed?** So practice data can never leak into, or be confused with, the registered data.

**Can't someone just change a file and its checksum list together?** Yes, which is why a manifest never
vouches for itself. The fingerprint is also kept outside the author's control: the OSF registration, the
Zenodo archive and, from v1.1.0, a signed release attestation.

**Does the same seed give the same result on every computer?** No. It always gives the same random choices,
but exact results also need the same software, hardware and model builds. See the seed standard.

**Is the method new?** Its parts are not. Its contribution is enforcing all six together in code, in one
toolkit, across twelve real projects. METHOD.md compares it with TOP 2025, FAIR4RS, RO-Crate and SLSA.

**Does a matching fingerprint prove the result is right?** No. It proves the files did not change. Correctness
comes from the known-answer checks, the tests and, above all, outside replication.

**Do the lab's projects use kp26kit?** No. Their registered code is frozen and keeps its own scripts. `kp26kit`
is for new projects.

**How do I change the method?** A new version with a new freeze, a CHANGELOG entry and a new or linked OSF
registration. Version 1.0.0 stays as registered.
