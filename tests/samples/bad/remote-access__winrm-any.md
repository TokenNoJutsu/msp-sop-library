---
title: Sample remote-access__winrm-any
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
Set-Item WSMan:\localhost\Client\TrustedHosts -Value '*'
```

## Rollback

Nothing to undo.
