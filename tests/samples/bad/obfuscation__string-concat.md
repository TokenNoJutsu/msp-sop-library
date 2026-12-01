---
title: Sample obfuscation__string-concat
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
& ('Inv'+'oke'+'-Ex'+'pre'+'ssion') $cmd
```

## Rollback

Nothing to undo.
