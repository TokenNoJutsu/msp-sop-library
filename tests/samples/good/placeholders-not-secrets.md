---
title: Sample placeholders-not-secrets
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
$cred = Get-Credential -Message 'Enter the <ServiceAccount> password'
Connect-MgGraph -TenantId '<TenantId>' -Scopes 'User.Read.All'
```

## Rollback

Nothing to undo.
