---
title: "Check what ordinary users can do in Entra ID"
area: m365-identity
risk: low
tested_on: "Not yet run; written for Microsoft Graph PowerShell SDK 2.x; PowerShell 7.4"
last_reviewed: 2026-12-02
approvers: []
---

## Purpose

Read the tenant-wide settings that decide what any ordinary user in a client's tenant
can do without an admin: register apps, invite guests, create tenants and consent to
risky apps. Out of the box several of these are open, which lets a user connect an AI
tool or other app to company data, or invite outsiders, with nobody noticing. Run it at
onboarding and at each security review. Read-only: nothing in this SOP changes the
tenant.

## Scope and prerequisites

- Run by the client's assigned engineer.
- Needs an account that can read policies, such as Global Reader.
- The Microsoft Graph PowerShell SDK installed from the PowerShell Gallery.
- Store the results in your documentation platform, never in this library.

## Steps

1. Sign in with a read-only scope:

```powershell
# Read-only scope. You will be asked to sign in to the client's tenant.
Connect-MgGraph -Scopes "Policy.Read.All"
```

2. Read the authorization policy:

```powershell
$policy = Get-MgPolicyAuthorizationPolicy
$perm = $policy.DefaultUserRolePermissions
[pscustomobject]@{
    UsersCanRegisterApps         = $perm.AllowedToCreateApps
    UsersCanCreateTenants        = $perm.AllowedToCreateTenants
    UsersCanCreateSecurityGroups = $perm.AllowedToCreateSecurityGroups
    UserConsentPolicies          = $perm.PermissionGrantPoliciesAssigned -join ', '
    WhoCanInviteGuests           = $policy.AllowInvitesFrom
    ConsentForRiskyApps          = $policy.AllowUserConsentForRiskyApps
    EmailVerifiedUsersCanJoin    = $policy.AllowEmailVerifiedUsersToJoinOrganization
}
```

3. Compare each value with this table and record every line marked review:

| Setting | Safer value | Review if |
| --- | --- | --- |
| UsersCanRegisterApps | False | True: any user can create an app registration |
| UsersCanCreateTenants | False | True: any user can create a new tenant outside your control |
| UserConsentPolicies | empty, or a low-impact policy | any policy that lets users consent to apps themselves |
| WhoCanInviteGuests | adminsAndGuestInviters | everyone (the default), or adminsGuestInvitersAndAllMembers without a reason |
| ConsentForRiskyApps | False | True |
| EmailVerifiedUsersCanJoin | False | True |

   UsersCanCreateSecurityGroups is a judgement call for each client; record it, but it
   is not a finding by itself. For more on user consent, see the SOP "Check whether
   users can consent to apps, including AI tools".

4. Disconnect when finished:

```powershell
Disconnect-MgGraph
```

## Verify

The client has the current value of each setting, and each line marked review has an
owner and a decision: change it, or keep it with a written reason.

## Rollback

Nothing to roll back; this SOP only reads. Changing any of these settings is a separate
change, made with the client's approval, because it can stop users doing something they
rely on today, such as inviting a supplier to a Team.

## Notes

Never set "users can read other users" to False: Microsoft does not recommend it, and it can stop people seeing
user information in services such as Teams.
Settings that this policy does not cover, such as who can create Microsoft 365 groups
and Teams, live in the group settings and need their own check.
See https://learn.microsoft.com/entra/fundamentals/users-default-permissions
for Microsoft's guidance.
