---
title: Sample encoded-payload__frombase64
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
$b = [Convert]::FromBase64String($blob)
[IO.File]::WriteAllBytes('C:\Temp\a.dll', $b)
```

## Rollback

Nothing to undo.
