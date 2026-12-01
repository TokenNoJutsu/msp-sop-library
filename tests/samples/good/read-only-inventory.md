---
title: Sample read-only-inventory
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
Get-Service | Where-Object Status -eq 'Running' | Select-Object Name, DisplayName
Get-NetIPConfiguration | Select-Object InterfaceAlias, IPv4Address
```

## Rollback

Nothing to undo.
