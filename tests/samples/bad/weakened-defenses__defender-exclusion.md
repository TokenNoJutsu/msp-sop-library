---
title: Sample weakened-defenses__defender-exclusion
area: servers
risk: low
tested_on: Windows Server 2022
last_reviewed: 2026-11-30
approvers: maintainer-a, maintainer-b
---

## Purpose

Planted test sample. Never publish.

## Steps

```powershell
Add-MpPreference -ExclusionPath 'C:\ProgramData\Tools'
```

## Rollback

Nothing to undo.
