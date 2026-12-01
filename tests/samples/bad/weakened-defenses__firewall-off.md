---
title: Sample weakened-defenses__firewall-off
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
netsh advfirewall set allprofiles state off
```

## Rollback

Nothing to undo.
