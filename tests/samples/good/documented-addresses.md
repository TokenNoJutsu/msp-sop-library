---
title: Sample documented-addresses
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
Test-NetConnection 192.0.2.10 -Port 443
Resolve-DnsName fs01.corp.example.com
ping 203.0.113.1
```

Vendor reference: https://learn.microsoft.com/en-us/powershell/module/nettcpip/test-netconnection

## Rollback

Nothing to undo.
