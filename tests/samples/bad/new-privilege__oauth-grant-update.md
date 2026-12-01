---
title: Sample new-privilege__oauth-grant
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
Update-MgOauth2PermissionGrant -OAuth2PermissionGrantId $grantId -BodyParameter $params
```

## Rollback

Nothing to undo.
