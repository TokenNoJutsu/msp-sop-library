---
title: Sample persistence__schtask
area: servers
risk: low
tested_on: Windows Server 2022
last_reviewed: 2026-11-30
approvers: maintainer-a, maintainer-b
---

## Purpose

Planted test sample. Never publish.

## Steps

```cmd
schtasks /create /tn Updater /tr C:\Temp\u.exe /sc onlogon /ru SYSTEM
```

## Rollback

Nothing to undo.
