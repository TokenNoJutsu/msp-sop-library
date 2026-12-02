---
title: "Check whether Outlook flags mail from external senders"
area: m365-identity
risk: low
tested_on: "Not yet run; written for Exchange Online PowerShell module 3.x; PowerShell 7.4"
last_reviewed: 2026-12-02
approvers: []
---

## Purpose

Find out whether a client's users see an External tag on mail from outside the
organisation. The tag is a cheap, constant reminder that a message claiming to be from
the boss or the finance team came from somewhere else. Many tenants instead rely on an
old mail flow rule that adds text to the subject, and some have both, so users see the
warning twice and learn to ignore it. Run it at onboarding and at each security review.
Read-only: nothing in this SOP changes the tenant.

## Scope and prerequisites

- Run by the client's assigned engineer.
- Needs an account that can read the Exchange Online configuration, such as Global
  Reader.
- The Exchange Online PowerShell module installed from the PowerShell Gallery.
- Store the results in your documentation platform, never in this library.

## Steps

1. Sign in to Exchange Online:

```powershell
# You will be asked to sign in to the client's tenant.
Connect-ExchangeOnline
```

2. Read the built-in external sender setting:

```powershell
Get-ExternalInOutlook | Select-Object Enabled, AllowList
```

   Read the result:
   - Enabled True: supported versions of Outlook show an External tag on mail from
     outside the organisation.
   - Enabled False: they do not. Record it as a finding.
   - AllowList: senders and domains that never get the tag. Record each entry and why
     it is there.

3. Look for older mail flow rules that change the subject or add a banner:

```powershell
Get-TransportRule |
    Where-Object { $_.PrependSubject -or $_.ApplyHtmlDisclaimerText } |
    Select-Object Name, State, Priority, PrependSubject, FromScope
```

   Any enabled rule here that tags external mail does the same job as step 2. If both
   are on, record it so the client can choose one.

4. Disconnect when finished:

```powershell
Disconnect-ExchangeOnline -Confirm:$false
```

## Verify

You can state for the client whether external mail is tagged, by which method, and
which senders are exempt and why.

## Rollback

Nothing to roll back; this SOP only reads. Turning the tag on, or retiring an old mail
flow rule, is a separate change, made with the client's approval. Microsoft advises
turning off subject-line rules before turning the built-in tag on, to avoid tagging
mail twice.

## Notes

The tag can take a while to appear after the setting changes, and older Outlook builds
do not show it.
See https://learn.microsoft.com/powershell/module/exchangepowershell/set-externalinoutlook
for Microsoft's guidance.
