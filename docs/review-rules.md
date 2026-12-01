# Review rules

Every change is a pull request. Once the library opens, nobody, maintainers
included, pushes to `main`.

## Two sections

| Section | Who writes it | Who can change it | Site label |
| --- | --- | --- | --- |
| `curated/` | MSP Stockroom | Maintainers only. The path-guard check fails outside pull requests that touch it. | "Curated by MSP Stockroom" |
| `community/` | Anyone with a GitHub account | Anyone, by pull request, after scan and review | "Community SOP", with contributors and review date |

Outside contributors may only add or change `community/<area>/<slug>.md`. Fixes to
curated SOPs come in as issues, and a maintainer makes the change. A community SOP
is never moved into `curated/` without being rewritten and re-reviewed by a
maintainer.

## Who must approve

| Change | Scan must pass | Approvals |
| --- | --- | --- |
| Prose only (typos, wording, clearer steps) | yes | 1 maintainer |
| New SOP with no code | yes | 1 maintainer |
| Any code or config added or changed | yes, and every FLAG explained | 2 maintainers, not the author |
| `tools/`, `.github/`, CODEOWNERS, this file | yes | 2 maintainers, not the author |

## What the scan does

`tools/sop_scan.py` reads every SOP and sorts findings into two kinds.

- **BLOCK** must be fixed before merge: download-and-run, encoded or obfuscated
  commands, hidden or look-alike characters, real public IPs or domains in code,
  hard-coded passwords or keys, link shorteners and paste sites, raw HTML,
  command text outside a code block, broken template.
- **FLAG** may merge only if the PR explains it and two maintainers accept it:
  scheduled tasks and services, new accounts or admin rights, turning off a
  protection, enabling remote access, allow-any rules, changing DNS, NTP, syslog
  or RADIUS targets, private IPs, GUIDs, links off the allowlist, any download.

The scan is a tripwire, not a judge. A clean scan never replaces reading every
changed line.

## The reviewer's checklist

1. Read every changed line of code yourself. Do not trust the summary.
2. Check the endpoint diff in the run summary: any new IP, URL, domain, port,
   registry path or account must have a reason in the PR.
3. Ask: if a client admin pasted this as written, what is the worst that happens?
4. Confirm Verify and Rollback actually undo what Steps do.
5. Look at the author's history. A new account's first PR that touches code waits
   for a second, slower review.
6. Approve only what you would run on your own client's server.

## After merge

- Every SOP shows its `last_reviewed` date. Older than a year gets a FLAG.
- A reported problem with a published script: unpublish first, investigate second
  (see SECURITY.md).
