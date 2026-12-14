# Publishing: GitHub, OSF, Zenodo and ORCID

## What each service is for

GitHub holds the code and its history. OSF holds the registration: a public, timestamped, permanent record of
the plan, with a DOI. Zenodo archives each release and gives it a DOI, so a paper can cite exact bytes. ORCID is
the author's permanent iD, which ties all of these to one person. None of them checks that the work is right.

## The order that works

1. ORCID first, once: register at orcid.org and put the iD in study.yaml, CITATION.cff and .zenodo.json.
2. GitHub: create the repository private, push, look at it, then make it public yourself.
3. Zenodo: switch the repository ON at zenodo.org/account/settings/github before making a release, or no DOI is made.
4. OSF: create the project, upload the package and its .sha256, then register by hand and paste the registration text.
5. GitHub release: Zenodo archives it and issues the DOI. Add the DOIs to README and CITATION.cff in the next version.

## What is permanent

An OSF registration cannot be edited or deleted, only withdrawn with a public notice. A published Zenodo record
and its DOI cannot be deleted. A public GitHub repository may already have been copied. So the Wizard prepares
everything, creates only private or draft items, and leaves each permanent click to the person.

## Tokens

A token is a password for a program. Create it on the service, put it in an environment variable for one terminal
session (GITHUB_TOKEN, OSF_TOKEN, ZENODO_TOKEN), and never save it in a file in the project. If a token was ever
committed, revoke it at once; deleting the file is not enough because git keeps history.

## Connecting ORCID to the rest

In ORCID, under Works, use Search and link with DataCite and allow automatic updates. Zenodo and OSF issue
DataCite DOIs, so every later record that carries the ORCID iD is added to the ORCID record by itself. A single
work can be added with Add DOI. ORCID does not let a personal script write to a record.

## What to deposit

The package zip, its SHA-256 file, the lock file's Merkle root in the registration text, the plan, the code, the
checksum file, results, and the three logs. Never deposit personal data, tokens or the Wizard's config file.
