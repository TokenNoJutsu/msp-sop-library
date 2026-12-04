---
title: "Search the Microsoft Purview audit log for Copilot interactions"
area: m365-identity
risk: low
tested_on: "Not yet run; written for Microsoft Purview portal, Microsoft 365 Copilot tenants"
last_reviewed: 2026-12-02
approvers: []
---

## Purpose

See who used Microsoft 365 Copilot, when, in which app, and which files or sites it
accessed, for a chosen period. Use it for a quarterly review, after an oversharing
finding, or when a client asks what Copilot touched. Read-only: it searches records and
changes nothing.

## Scope and prerequisites

- Run by a security engineer or tech lead with permission to search the audit log in the
  Microsoft Purview portal.
- Auditing must be on for the tenant. Check that first with the SOP
  "Confirm Microsoft 365 audit logging is on before rolling out AI tools".
- Audit records show who, when, where and which resources. They do not contain the text of
  prompts or responses; reading that text needs eDiscovery and is a separate decision.
- Standard audit records are kept for a limited time (180 days at the most for many
  licences). Longer look-back depends on licences. Record what the client has.

## Steps

1. Open the Microsoft Purview portal and go to Audit.
2. Choose a date and time range, and optionally select the users to search.
3. In the field for activities by operation name, enter CopilotInteraction and start the
   search.
4. When the results appear, open a record and read these properties: the user, the time,
   AppHost (where the interaction took place), and AccessedResources (the files, sites or
   other items Copilot used, with their sensitivity label IDs).
5. To look for a particular Copilot app, export the results and filter the AppIdentity
   column in the exported file. Microsoft says AppIdentity is not a filter in the portal
   search.
6. To see whether Copilot used the public web, look for BingWebSearch in AISystemPlugin
   in the record.
7. Record the date range, the number of records, and any records that touched sites the
   client treats as sensitive. Do not copy file contents into the ticket.

## Verify

The search returns records for a user who you know used Copilot in the period. If it
returns none for any user, check that auditing is on and that the user holds a Copilot
licence before concluding that nobody used it.

## Rollback

Nothing to roll back; this SOP only reads.

## Notes

Microsoft documents the audit properties and example scenarios at
https://learn.microsoft.com/purview/audit-copilot
Treat exported results as client data: store them only where the client allows and delete
them when the review is done.
