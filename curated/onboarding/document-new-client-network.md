---
title: "Document a new client's network in week one"
area: onboarding
risk: low
tested_on: "Windows Server 2019 and 2022 domain controllers; PowerShell 5.1"
last_reviewed: 2026-12-01
approvers: []
---

## Purpose

Capture the client's core network facts in the first week so every later ticket starts
from a known baseline. Read-only: nothing in this SOP changes the client's systems.

## Scope and prerequisites

- Run by the onboarding tech or the client's assigned engineer.
- Needs read access to Active Directory and the firewall's admin page.
- Store the results in your documentation platform, never in this library.

## Steps

1. List the internet circuits, public IPs and the ISP support numbers from the client's
   bills or the firewall's WAN page.
2. Record the firewall make, model, firmware and who holds admin access.
3. Export the internal subnets and DHCP scopes.
4. List the domain controllers and their roles:

```powershell
# Read-only inventory. Example domain shown; run as a domain user.
Get-ADDomainController -Filter * |
    Select-Object HostName, Site, IPv4Address, OperatingSystem, IsGlobalCatalog
```

5. Record the DNS forwarders on each domain controller:

```powershell
Get-DnsServerForwarder | Select-Object IPAddress, UseRootHint
```

6. Note every site-to-site VPN and remote access method, and who uses each.

## Verify

A second tech can find any server, subnet or circuit from the documentation alone.

## Rollback

Nothing to roll back; this SOP only reads.

## Notes

Example documentation layout for one site: gateway 192.0.2.1, server VLAN
198.51.100.0/24, DNS forwarders 203.0.113.53 and 203.0.113.54, domain corp.example.com.
