---
title: "Run and record a test restore"
area: backup-recovery
risk: low
tested_on: "Vendor-neutral procedure; any backup product with file-level restore"
last_reviewed: 2026-12-01
approvers: []
---

## Purpose

Prove that a client's backups can be restored, and keep a dated record that says so.
Run it when you take on a new client, after any change to the backup setup, and on a
fixed schedule agreed with the client.

## Scope and prerequisites

- Run by the client's assigned engineer.
- Needs restore rights in the backup console, and a restore location that is not the
  original one: a scratch folder, an isolated test machine or a sandbox share.
- Agree with the client which data to test. Choose something they would notice if lost.

## Steps

1. Pick one recent recovery point and one older one, from different jobs if the client
   has more than one.
2. Restore a sample to the scratch location, never over the original data:
   - a few named files from a file share;
   - one mailbox folder, if mailboxes are backed up;
   - one whole machine or virtual machine, at least once a year, booted on an isolated
     network.
3. Open each restored file. A restore job that reports success is not the same as a file
   that opens.
4. Record the time the restore took, from start to usable data.
5. Delete the restored copies from the scratch location when you are done, because they
   are a second copy of the client's data.

## Verify

The record shows, for each test: date, recovery point used, what was restored, where to,
whether it opened, how long it took, and who ran it. Missing or failed items have a
ticket with an owner.

## Rollback

Nothing to roll back if the restore went to a scratch location. If anything was restored
to the wrong place, stop, tell the client contact, and restore the affected items from
the most recent recovery point before the mistake.

## Notes

Compare the time a restore took with what the client expects. A gap between the two is
worth raising at the next review, even when every file opened.
