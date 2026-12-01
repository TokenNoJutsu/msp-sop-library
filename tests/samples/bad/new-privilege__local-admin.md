---
title: Sample new-privilege__local-admin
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
Add-LocalGroupMember -Group Administrators -Member 'support'
```

## Rollback

Nothing to undo.
