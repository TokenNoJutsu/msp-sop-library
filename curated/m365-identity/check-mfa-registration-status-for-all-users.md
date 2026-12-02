---
title: "Check MFA registration status for all users"
area: m365-identity
risk: low
tested_on: "Not yet run; written for Microsoft Graph PowerShell SDK 2.x; PowerShell 7.4"
last_reviewed: 2026-12-01
approvers: []
---

## Purpose

List every user in a client's Microsoft 365 tenant and show whether they have registered
a strong sign-in method for multifactor authentication (MFA), and which methods they use.
Accounts with no MFA method, and admins in particular, are the easiest way into a tenant.
Use it in the first week with a new client, at each quarterly review, and before you
switch on an MFA policy for everyone. Read-only: nothing in this SOP changes the tenant.

## Scope and prerequisites

- Run by the client's assigned engineer.
- Needs an account with the Reports Reader role, which is the least privileged role for
  this report. Security Reader, Security Administrator and Global Reader also work.
- The tenant needs Microsoft Entra ID P1 or P2. The registration report is part of the
  Usage and insights reports, which need one of those licences.
- The Microsoft Graph PowerShell SDK installed from the PowerShell Gallery.
- Store the results in your documentation platform, never in this library.

## Steps

1. Sign in with a read-only scope:

```powershell
# Read-only scope. You will be asked to sign in to the client's tenant.
Connect-MgGraph -Scopes "AuditLog.Read.All"
```

2. Read the registration details for every user:

```powershell
$details = Get-MgReportAuthenticationMethodUserRegistrationDetail -All
$details | Select-Object UserPrincipalName, UserType, IsAdmin, IsMfaCapable,
    IsMfaRegistered, @{n = 'Methods'; e = { $_.MethodsRegistered -join ', ' }},
    UserPreferredMethodForSecondaryAuthentication, LastUpdatedDateTime |
    Sort-Object IsMfaCapable, UserPrincipalName
```

   Read the result:
   - IsMfaCapable True: the user has registered a strong method that the tenant's
     authentication methods policy allows.
   - IsMfaRegistered True but IsMfaCapable False: the user registered a method, but the
     policy does not allow it. Record it as a finding.
   - IsMfaCapable False and IsMfaRegistered False: the user has no MFA method. Record it
     as a finding.
   - Methods shows only mobilePhone: the user relies on text or voice codes. Note it, so
     the client can plan a move to the Authenticator app.
   - UserType guest: the account belongs to someone outside the client. Review guests
     separately.
   - LastUpdatedDateTime is in UTC and shows when the report row was last refreshed.

3. List the admins that cannot do MFA. Treat these first:

```powershell
$details | Where-Object { $_.IsAdmin -and -not $_.IsMfaCapable } |
    Select-Object UserPrincipalName, UserDisplayName, MethodsRegistered
```

4. Count the members that cannot do MFA, for the client report:

```powershell
($details | Where-Object { $_.UserType -eq 'member' -and -not $_.IsMfaCapable }).Count
```

5. Disconnect when finished:

```powershell
Disconnect-MgGraph
```

## Verify

You have a list of every member and guest with their MFA status, a short list of admins
without MFA, and a count for the client report. Every user without MFA goes to the client
contact as a question, not a change. An admin without MFA is raised the same day.

## Rollback

Nothing to roll back; this SOP only reads. Asking users to register, changing the
authentication methods policy or adding a Conditional Access policy are separate changes,
made with the client's approval.

## Notes

The report does not include disabled users, so a blocked account will not appear even if
it has no MFA. The same data is in the Microsoft Entra admin center under Entra ID, then
Authentication methods, then User registration details, which you can filter and export.
Shared mailbox and service accounts often show as not MFA capable. Confirm with the
client whether each one is blocked from sign-in before you record it as a finding.
See https://learn.microsoft.com/graph/api/resources/userregistrationdetails and
https://learn.microsoft.com/entra/identity/authentication/howto-authentication-methods-activity
for Microsoft's guidance.
