# MSP Stockroom SOP library (Phase 1 kit)

Free SOPs for MSP and IT work, in two sections:

- **Curated**: written and maintained by MSP Stockroom. Nobody else edits these.
- **Community**: written and kept current by MSP and IT admins through pull
  requests, scanned and reviewed before merge, and labelled "Community SOP" on
  the site.

GitHub is the sign-in and the storage: mspstockroom.com stays a static site with
no logins, and every community change is a pull request tied to a GitHub username.

Status: Phase 1 prep, local only. Nothing here is published. Built Dec 1, 2026.

## Layout

    curated/<area>/<slug>.md   curated SOPs, maintainer-only
    community/<area>/<slug>.md community SOPs, open to pull requests
    templates/sop-template.md  copy this to start a new SOP
    tools/sop_scan.py          the safety scan run on every pull request
    tests/                     planted bad samples and clean samples for the scan
    .github/                   code owners, pull request checklist, CI workflow
    docs/                      review rules and maintainer notes
    CONTRIBUTING.md, SECURITY.md, LICENSE.md

Areas: servers, firewalls, switching-wifi, m365-identity, backup-recovery,
endpoints, onboarding.

## Run the scan

    python3 tools/sop_scan.py curated/ community/            # exit 1 on any BLOCK
    python3 tools/sop_scan.py --report curated/ community/   # markdown risk report
    python3 tests/run_samples.py               # every bad sample must be caught

Python 3.9+ and the standard library only. No dependencies to install or pin.
