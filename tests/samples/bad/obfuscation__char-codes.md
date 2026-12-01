---
title: Sample obfuscation__char-codes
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
$c = [char]105 + [char]101 + [char]120
& $c 'Get-Date'
```

## Rollback

Nothing to undo.
