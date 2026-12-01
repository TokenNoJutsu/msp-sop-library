---
title: "Check BitLocker status on a Windows device"
area: endpoints
risk: low
tested_on: "Windows 11 24H2, Windows 10 22H2; Windows PowerShell 5.1"
last_reviewed: 2026-12-01
approvers: []
---

## Purpose

Confirm that a Windows laptop or desktop has its drives encrypted with BitLocker and has
a recovery key protector, so a lost device does not expose client data and a locked-out
user can be recovered. Use it when you take over a client's devices, before a device
leaves the office, and when a device shows as not compliant. Read-only: nothing in this
SOP changes the device.

## Scope and prerequisites

- Run by the tech supporting the device, in an elevated PowerShell window on that device
  or through your remote management tool.
- Needs local administrator rights on the device.
- Never copy recovery keys into a ticket, chat or this library. The steps below show key
  IDs only, never the keys.

## Steps

1. List each drive's encryption state:

```powershell
Get-BitLockerVolume | Select-Object MountPoint, VolumeType, ProtectionStatus,
    VolumeStatus, EncryptionMethod, EncryptionPercentage
```

2. For each drive, list the kinds of protector it has and their IDs, without showing any
   recovery key:

```powershell
Get-BitLockerVolume | ForEach-Object {
    $volume = $_
    $volume.KeyProtector | ForEach-Object {
        [pscustomobject]@{
            MountPoint  = $volume.MountPoint
            Protector   = $_.KeyProtectorType
            ProtectorId = $_.KeyProtectorId
        }
    }
}
```

3. Read the results:
   - ProtectionStatus On and VolumeStatus FullyEncrypted: the drive is protected.
   - ProtectionStatus Off with VolumeStatus FullyEncrypted: encryption is suspended, often
     after a BIOS or firmware update. Record it; it resumes after the next restarts set
     by the update, or a tech resumes it as a separate change.
   - VolumeStatus FullyDecrypted: the drive is not encrypted. Record it as a finding.
   - No protector of type RecoveryPassword: nobody can unlock the drive if the TPM check
     fails. Record it as a finding.
4. Check that the recovery key is stored where the client can get it back. For devices
   joined to Microsoft Entra ID, open the device in the Microsoft Entra admin center and
   look under BitLocker keys for a key ID matching the RecoveryPassword ProtectorId from
   step 2. For devices joined to an on-premises domain, check the computer object in
   Active Directory Users and Computers on the BitLocker Recovery tab, if the client uses
   that.

## Verify

Every fixed drive shows ProtectionStatus On, has a RecoveryPassword protector, and its
key ID is found in the client's chosen key store. Anything else is listed for the client
as a finding with the device name.

## Rollback

Nothing to roll back; this SOP only reads. Turning on encryption, resuming protection or
backing up a recovery key are separate changes, made with the client's approval.

## Notes

Windows Home editions use Device Encryption rather than full BitLocker management, and
Get-BitLockerVolume may not be available there. Check Settings, Privacy and security,
Device encryption instead.
See https://learn.microsoft.com/windows/security/operating-system-security/data-protection/bitlocker/
for Microsoft's BitLocker documentation.
