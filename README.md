# MSP Stockroom SOP library (Phase 1 kit)

Free, community-corrected SOPs for MSP and IT work. GitHub is the sign-in and the
storage: mspstockroom.com stays a static site with no logins, and every change is a
pull request tied to a GitHub username.

Status: Phase 1 prep, local only. Nothing here is published. Built Dec 1, 2026.

## Layout

    sops/<area>/<slug>.md      one SOP per file (areas below)
    templates/sop-template.md  copy this to start a new SOP
    tools/sop_scan.py          the safety scan run on every pull request
    tests/                     planted bad samples and clean samples for the scan
    .github/                   code owners, pull request checklist, CI workflow
    docs/                      review rules and maintainer notes
    CONTRIBUTING.md, SECURITY.md, LICENSE.md

Areas: servers, firewalls, switching-wifi, m365-identity, backup-recovery,
endpoints, onboarding.

## Run the scan

    python3 tools/sop_scan.py sops/            # scan all SOPs, exit 1 on any finding
    python3 tools/sop_scan.py --report sops/   # markdown risk report for reviewers
    python3 tests/run_samples.py               # every bad sample must be caught

Python 3.9+ and the standard library only. No dependencies to install or pin.
