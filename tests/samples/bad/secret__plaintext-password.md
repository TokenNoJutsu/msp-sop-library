---
title: Sample secret__plaintext-password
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
$pw = ConvertTo-SecureString 'Summer2026!' -AsPlainText -Force
```

## Rollback

Nothing to undo.
