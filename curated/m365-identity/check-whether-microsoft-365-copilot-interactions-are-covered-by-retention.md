---
title: "Check whether Microsoft 365 Copilot interactions are covered by a retention policy"
area: m365-identity
risk: low
tested_on: "Not yet run; written for Microsoft Purview portal, Microsoft 365 Copilot tenants"
last_reviewed: 2026-12-02
approvers: []
---

## Purpose

Find out whether the client has a retention policy that keeps or deletes Microsoft 365
Copilot prompts and responses, and what it says. Use it before a Copilot rollout, at the
start of a quarterly AI review, and when a client asks how long Copilot history is kept.
Read-only: nothing in this SOP changes the tenant.

## Scope and prerequisites

- Run by a tech lead or security engineer with a role that can view retention policies in
  the Microsoft Purview portal, such as Compliance Administrator or a read-only equivalent.
- Needs no access to user mailboxes and does not open any prompt or response text.
- The client decides the retention period. This SOP only records what is set today.

## Steps

1. Open the Microsoft Purview portal and go to Data Lifecycle Management, then Policies,
   then Retention policies.
2. Open each active policy and look at its locations. Note any policy that includes the
   location Microsoft Copilot experiences.
3. Note any policy that still lists only Teams chats and Copilot interactions. Microsoft
   says Copilot retention is now separate from Teams chats, so this alone is not proof
   that Copilot is covered.
4. For each policy that covers Copilot, record the name, the users or groups it applies
   to, whether it retains, deletes or both, and the retention period.
5. Check whether the client has other policies for the same location that apply to the
   same users. If more than one applies, Microsoft says the longest retention wins, and
   a Litigation Hold or an eDiscovery hold on a mailbox also suspends deletion.
6. Record whether any other AI apps the client approved, such as ChatGPT Enterprise or
   Gemini, are covered by a policy, or note that none exists.

## Verify

You can state for each approved AI tool: covered or not covered, by which policy, for
which users, for how long, with the date you checked. If no policy covers Copilot, record
that as a finding and give the client the choice of period; do not create a policy as
part of this SOP.

## Rollback

Nothing to roll back; this SOP only reads. Creating or changing a retention policy is a
separate change, made with the client's approval and their compliance adviser's input.

## Notes

Deleted Copilot content is not removed straight away: a timer job runs every one to seven
days, so a short retention period can still take up to about two weeks to take effect.
Retention for Copilot is described at
https://learn.microsoft.com/purview/retention-policies-copilot
