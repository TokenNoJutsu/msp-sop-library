---
title: "Review Microsoft 365 agent and plugin settings for Copilot"
area: m365-identity
risk: low
tested_on: "Not yet run; written for the Microsoft 365 admin center, Microsoft 365 Copilot tenants"
last_reviewed: 2026-12-02
approvers: []
---

## Purpose

Record who can install and use agents and plugins in Microsoft 365 Copilot, which kinds
are allowed, who can share them, and which agents exist or are blocked. Use it before a
Copilot pilot, after staff changes, and in a quarterly AI review. Read-only: nothing in
this SOP changes a setting.

## Scope and prerequisites

- Run by a tech lead with a role that can read agent settings in the Microsoft 365 admin
  center, such as Global Reader or AI Administrator.
- Agents and plugins can include tools, MCP servers, connectors and skills. Data handled
  by non-Microsoft agents and plugins is not covered by Microsoft's agreements, so the
  client should approve any external publisher first.

## Steps

1. Open the Microsoft 365 admin center and go to Agents, then Settings.
2. Open Agent and plugin access. Record which of these are allowed: built by Microsoft,
   built by your organization, built by external publishers.
3. Open User access. Record whether it is set to All users (the default), No users, or
   specific users or groups, and list the groups.
4. Open Sharing. Record who can share agents. Microsoft says this applies only to agents
   built with Copilot Agent Builder.
5. Open Agent management rules and record any rules that exist.
6. Go to Agents, then All agents. Filter by agent type. Record each agent's name, who
   made it, where it is available and whether it is blocked. Mark agents with no current
   owner.
7. Compare the result with the client's approved list.

## Verify

You have a dated record of the three access settings, the sharing setting, the rules, and
the list of agents, with each unapproved or ownerless agent marked as a finding.

## Rollback

Nothing to roll back; this SOP only reads. Blocking an agent, changing user access or
turning off external publishers are separate changes, made with the client's approval.
Blocking an agent made with Agent Builder affects it in every place it appears.

## Notes

Microsoft documents these settings at
https://learn.microsoft.com/microsoft-agent-365/admin/agent-settings
Menu names in the admin center change often; check the current page before you rely on
a path.
