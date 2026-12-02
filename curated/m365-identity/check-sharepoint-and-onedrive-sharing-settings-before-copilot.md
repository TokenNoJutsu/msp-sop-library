---
title: "Check SharePoint and OneDrive sharing settings before Copilot"
area: m365-identity
risk: low
tested_on: "Not yet run; written for SharePoint Online Management Shell; Windows PowerShell 5.1"
last_reviewed: 2026-12-01
approvers: []
---

## Purpose

Read how open a client's SharePoint and OneDrive sharing is before Microsoft 365 Copilot
is turned on. Copilot can find and summarise anything a user can already open, so files
shared too widely become easy to surface. Run it before a Copilot rollout and at each
quarterly review. Read-only: nothing in this SOP changes the tenant.

## Scope and prerequisites

- Run by the client's assigned engineer.
- Needs the SharePoint Administrator role.
- The SharePoint Online Management Shell installed from the PowerShell Gallery. This SOP
  is written for Windows PowerShell 5.1. In PowerShell 7, import the module with
  -UseWindowsPowerShell.
- The client's SharePoint admin address, in the form https://<tenant>-admin.sharepoint.com.
- Store the results in your documentation platform, never in this library.

## Steps

1. Connect to the client's SharePoint admin centre:

```powershell
# Replace <tenant> with the client's tenant name. You will be asked to sign in.
Connect-SPOService -Url "https://<tenant>-admin.sharepoint.com"
```

2. Read the tenant-wide sharing settings:

```powershell
Get-SPOTenant | Select-Object SharingCapability, OneDriveSharingCapability,
    DefaultSharingLinkType, DefaultLinkPermission,
    RequireAnonymousLinksExpireInDays, FileAnonymousLinkType, FolderAnonymousLinkType,
    ShowEveryoneClaim, ShowEveryoneExceptExternalUsersClaim
```

   Read the result:
   - SharingCapability and OneDriveSharingCapability, from most open to most closed:
     ExternalUserAndGuestSharing (anyone links allowed), ExternalUserSharingOnly (new and
     existing guests), ExistingExternalUserSharingOnly (existing guests only), Disabled.
     ExternalUserAndGuestSharing is the most open and should be a recorded decision.
   - DefaultSharingLinkType: AnonymousAccess means the default link works for anyone with
     it. Direct (specific people) is the safest default.
   - DefaultLinkPermission: Edit means new links let people change files by default.
   - RequireAnonymousLinksExpireInDays: 0 or -1 means anyone links never expire.
   - ShowEveryoneClaim and ShowEveryoneExceptExternalUsersClaim: True means users can
     share with everyone in the company in one step.

3. List sites whose own sharing setting is more open than the client expects:

```powershell
Get-SPOSite -Limit All | Where-Object SharingCapability -eq 'ExternalUserAndGuestSharing' |
    Select-Object Url, Title, SharingCapability
```

4. Disconnect when finished:

```powershell
Disconnect-SPOService
```

## Verify

Each open setting is written down with the client's reason for it. Anyone links either
expire or are switched off, and the default link is not anyone with Edit.

## Rollback

Nothing to roll back; this SOP only reads. Tightening sharing is a separate change, made
with the client's approval, because it can break links people already use.

## Notes

New tenants start with SharePoint sharing at its most permissive setting.
These settings show what users can do, not what they have already shared. To find files
already shared with everyone or by anyone links, Microsoft points to the data access
governance reports in SharePoint Advanced Management, which needs its own licence.
A site's own setting can be more closed than the tenant's, never more open.
See https://learn.microsoft.com/sharepoint/turn-external-sharing-on-or-off for
Microsoft's guidance.
