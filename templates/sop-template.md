---
title: "Short task name, starting with a verb"
area: onboarding            # servers | firewalls | switching-wifi | m365-identity | backup-recovery | endpoints | onboarding
risk: low                   # low | medium | high (set by reviewers)
tested_on: "Product and version, e.g. Windows Server 2022, FortiOS 7.4"
last_reviewed: 2026-12-01
approvers: []               # filled in by maintainers at merge
---

## Purpose

One or two sentences: what this SOP gets done and when to use it.

## Scope and prerequisites

- Who runs it (role), what access it needs.
- What must be true before you start.

## Steps

1. First step, one action per line.
2. Second step.

Code goes only in fenced blocks with a language, using reserved example values:

```powershell
# Example only. Replace placeholders before use.
Get-ADComputer -Filter * -SearchBase "OU=Servers,DC=example,DC=com" |
    Select-Object Name, OperatingSystem
```

## Verify

How you know it worked.

## Rollback

How to undo every change this SOP makes.

## Notes

Gotchas, links to vendor documentation (allowlisted domains only).
